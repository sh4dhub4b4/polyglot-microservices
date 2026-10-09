from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from uuid6 import uuid7

from infrastructure.supabase_client import get_client, get_one
from infrastructure.orm_models import UserRole, TenantType
from use_cases.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Auth"])


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    email: str
    password: str
    display_name: str
    role: UserRole = UserRole.STUDENT
    tenant_id: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    role: str
    tenant_id: str
    display_name: str


@router.post("/login",
    response_model=TokenResponse,
    summary="Login with email and password")
def login(body: LoginRequest):
    client = get_client()
    result = client.table("users").select("*").eq("email", body.email).limit(1).execute()
    if not result.data:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    user = result.data[0]
    if not user.get("hashed_password"):
        raise HTTPException(status_code=401, detail="Password login not enabled for this account. Use SSO.")
    if not verify_password(body.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = create_access_token(user["id"], user["role"], user["tenant_id"])
    return TokenResponse(
        access_token=token,
        user_id=str(user["id"]),
        role=user["role"],
        tenant_id=str(user["tenant_id"]),
        display_name=user.get("display_name") or user["email"],
    )


@router.post("/register",
    response_model=TokenResponse,
    status_code=201,
    summary="Register a new user")
def register(body: RegisterRequest):
    client = get_client()
    existing = client.table("users").select("*").eq("email", body.email).limit(1).execute()
    if existing.data:
        raise HTTPException(status_code=409, detail="Email already registered.")

    if body.tenant_id:
        tenant = client.table("tenants").select("*").eq("id", body.tenant_id).limit(1).execute()
        if not tenant.data:
            raise HTTPException(status_code=404, detail="Tenant not found.")
        t = tenant.data[0]
        tenant_id = t["id"]
        tenant_path = t["path"]
    else:
        domain = body.email.split("@")[-1].replace(".", "_")
        path = domain
        tid = str(uuid7())
        client.table("tenants").insert({
            "id": tid,
            "name": body.email.split("@")[-1],
            "type": TenantType.UNIVERSITY.value,
            "path": path,
            "compute_credits": 500.0,
            "subscription_tier": "Starter",
        }).execute()
        tenant_id = tid
        tenant_path = path

    uid = str(uuid7())
    client.table("users").insert({
        "id": uid,
        "email": body.email,
        "display_name": body.display_name or body.email.split("@")[0],
        "role": body.role.value,
        "tenant_id": tenant_id,
        "tenant_path": tenant_path,
        "hashed_password": hash_password(body.password),
    }).execute()

    token = create_access_token(uid, body.role.value, tenant_id)
    return TokenResponse(
        access_token=token,
        user_id=uid,
        role=body.role.value,
        tenant_id=str(tenant_id),
        display_name=body.display_name or body.email.split("@")[0],
    )
