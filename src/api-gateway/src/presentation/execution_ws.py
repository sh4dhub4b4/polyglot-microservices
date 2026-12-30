from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import os, uuid, json, asyncio, time
import redis.asyncio as redis
from infrastructure.supabase_client import get_client, get_one
from presentation.metrics_router import pod_spawns_total
from use_cases.wasm_router import is_lightweight_payload
from use_cases.local_executor import execute_local
from use_cases.auth_service import decode_access_token
from uuid6 import uuid7

router = APIRouter()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)


@router.websocket("/ws/execute")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    pubsub = None
    task_id = str(uuid.uuid4())

    try:
        data = await websocket.receive_text()
        payload = json.loads(data)
        payload["task_id"] = task_id

        ENV = os.getenv("ENV", "production")
        token = payload.get("token")
        jwt_payload = decode_access_token(token) if token else None

        if ENV == "development" and not jwt_payload:
            student_id_str = payload.get("student_id", "00000000-0000-0000-0000-000000000000")
            payload["student_id"] = student_id_str
        elif not jwt_payload:
            await websocket.send_json({"status": "error", "message": "Authentication required. Provide a valid token."})
            await websocket.close(code=1008)
            return
        else:
            student_id_str = jwt_payload.get("sub")
            user_role = (jwt_payload.get("role") or "").upper()
            if user_role not in ["STUDENT", "FACULTY", "ADMIN"]:
                await websocket.send_json({"status": "error", "message": f"Role '{user_role}' is not authorized to execute code."})
                await websocket.close(code=1008)
                return
            payload["student_id"] = student_id_str

        env_type = payload.get("env_type") or payload.get("language")

        if env_type:
            pod = get_one("pod_catalog", [("id", env_type)])
            if pod and pod.get("custom_env_id"):
                if not student_id_str:
                    await websocket.send_json({"status": "error", "message": "Missing student_id for custom pod access."})
                    await websocket.close(code=1008)
                    return
                try:
                    student_uuid = uuid.UUID(student_id_str)
                except ValueError:
                    await websocket.send_json({"status": "error", "message": "Invalid student_id format."})
                    await websocket.close(code=1008)
                    return
                enrollments = get_client().table("enrollments").select("*, course_offerings!inner(*)").eq("student_id", student_id_str).eq("course_offerings.faculty_id", str(pod["owner_faculty_id"])).execute()
                if not enrollments.data:
                    await websocket.send_json({"status": "error", "message": "403 Forbidden: You are not enrolled in a course authorized for this custom environment."})
                    await websocket.close(code=1008)
                    return

        mode = payload.get("mode", "batch")

        source_code = payload.get("source_code", "")
        skip_lightweight = os.getenv("SKIP_LIGHTWEIGHT", "0") == "1"
        use_local_exec = (os.getenv("USE_LOCAL_DB", "").lower() in ("true", "1", "yes") or not skip_lightweight)
        if use_local_exec and is_lightweight_payload(source_code, env_type):
            await websocket.send_json({"status": "queued", "message": "Request queued securely. Preparing engine..."})
            await websocket.send_json({"status": "executing", "message": "Executing in isolated engine..."})
            stdin_input = payload.get("stdin_data", "")
            exec_time_ms = 0
            try:
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(None, execute_local, source_code, env_type, stdin_input)
                exec_time_ms = result.execution_time_ms
                await websocket.send_json({
                    "status": "completed",
                    "message": "Execution finished successfully",
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "exit_code": result.exit_code,
                    "execution_time_ms": exec_time_ms,
                })
            except Exception as e:
                await websocket.send_json({
                    "status": "error",
                    "message": f"Execution failed: {e}",
                })
            _deduct_credits(student_id_str, env_type, task_id, exec_time_ms)
            return

        try:
            pubsub = redis_client.pubsub()
            await pubsub.subscribe(f"task_status_{task_id}")
        except Exception as e:
            # Redis is not running locally; fallback directly to local engine
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, execute_local, source_code, env_type, payload.get("stdin_data", ""))
            await websocket.send_json({
                "status": "completed",
                "message": "Execution finished via isolated fallback engine",
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": result.exit_code,
                "execution_time_ms": result.execution_time_ms,
            })
            _deduct_credits(student_id_str, env_type, task_id, result.execution_time_ms)
            return

        await websocket.send_json({"status": "queued", "message": "Request queued securely. Waiting for cluster resources..."})

        course_code = payload.get("course_code", "unknown")
        pod_spawns_total.labels(course_code=course_code, env_type=env_type or "unknown").inc()
        await redis_client.rpush("execution_queue", json.dumps(payload))

        if mode == "interactive":
            last_update = None

            async def forward_status_to_frontend():
                nonlocal last_update
                async for message in pubsub.listen():
                    if message["type"] == "message":
                        update = json.loads(message["data"])
                        last_update = update
                        try:
                            await websocket.send_json(update)
                        except WebSocketDisconnect:
                            return
                        except Exception:
                            return
                        if update.get("status") in ["completed", "compile_error", "timeout", "error"]:
                            return

            async def forward_stdin_to_worker():
                try:
                    while True:
                        data = await websocket.receive_text()
                        try:
                            input_payload = json.loads(data)
                            if "stdin_data" in input_payload or "close_stdin" in input_payload:
                                await redis_client.publish(f"task_stdin_{task_id}", json.dumps(input_payload))
                        except json.JSONDecodeError:
                            await redis_client.publish(f"task_stdin_{task_id}", json.dumps({"stdin_data": data + "\n"}))
                except WebSocketDisconnect:
                    await redis_client.publish(f"task_stdin_{task_id}", json.dumps({"close_stdin": True}))
                except Exception:
                    pass

            status_task = asyncio.create_task(forward_status_to_frontend())
            stdin_task = asyncio.create_task(forward_stdin_to_worker())
            try:
                await status_task
            except (WebSocketDisconnect, Exception):
                pass
            stdin_task.cancel()
            try:
                await stdin_task
            except asyncio.CancelledError:
                pass
            if last_update and last_update.get("status") in ["completed"]:
                exec_time_ms = last_update.get("execution_time_ms", 500.0)
                _deduct_credits(student_id_str, env_type, task_id, exec_time_ms)
        else:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    update = json.loads(message["data"])
                    await websocket.send_json(update)
                    if update.get("status") in ["completed", "error"]:
                        exec_time_ms = update.get("execution_time_ms", 500.0)
                        _deduct_credits(student_id_str, env_type, task_id, exec_time_ms)
                        break

    except WebSocketDisconnect:
        pass
    finally:
        if pubsub:
            await pubsub.unsubscribe(f"task_status_{task_id}")
            await pubsub.close()


def _deduct_credits(student_id_str: str, env_type: str, task_id: str, exec_time_ms: float):
    try:
        client = get_client()
        student = client.table("users").select("*").eq("id", student_id_str).limit(1).execute()
        if not student.data:
            return
        s = student.data[0]
        tenant = client.table("tenants").select("*").eq("id", s["tenant_id"]).limit(1).execute()
        if not tenant.data:
            return
        t = tenant.data[0]
        pod = client.table("pod_catalog").select("*").eq("id", env_type).limit(1).execute()
        base_cost = pod.data[0]["base_cost"] if pod.data else 1.0
        credits_to_deduct = max(0.01, (exec_time_ms / 1000.0) * base_cost)
        remaining = max(0.0, t["compute_credits"] - credits_to_deduct)
        client.table("tenants").update({"compute_credits": remaining}).eq("id", s["tenant_id"]).execute()
        client.table("billing_transactions").insert({
            "id": str(uuid7()),
            "tenant_id": s["tenant_id"],
            "student_id": s["id"],
            "task_id": task_id,
            "pod_id": env_type,
            "credits_deducted": credits_to_deduct,
            "execution_time_ms": exec_time_ms,
        }).execute()
        print(f"[BILLING] Deducted {credits_to_deduct:.4f} credits from {t['name']}. Remaining: {remaining:.2f}")
    except Exception as e:
        print(f"[BILLING ERROR] Failed to deduct credits: {e}")
