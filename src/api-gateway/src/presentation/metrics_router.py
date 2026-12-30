from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
import prometheus_client
from prometheus_client import Counter, Histogram, Gauge

router = APIRouter(tags=["Observability"])

# 1. Platform Infrastructure & Pod Metrics
pod_spawns_total = Counter(
    "polyglot_pod_spawns_total",
    "Total number of pods spawned",
    ["course_code", "env_type"]
)

available_sandboxes = Gauge(
    "polyglot_available_pods",
    "Current number of idle pre-warmed sandbox pods available in cluster",
    ["namespace"]
)

# 2. HTTP Traffic & Request Rates
http_requests_total = Counter(
    "polyglot_http_requests_total",
    "Total HTTP requests received by API Gateway",
    ["method", "endpoint", "status"]
)

# 3. Code Execution & Grader Telemetry
code_execution_seconds = Histogram(
    "polyglot_code_execution_seconds",
    "Time taken to execute code inside sandboxes",
    ["env_type"]
)

grader_duration_seconds = Histogram(
    "polyglot_grader_duration_seconds",
    "Distribution of autograder execution runtimes",
    ["language", "status"],
    buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0]
)

grader_memory_kb = Histogram(
    "polyglot_grader_memory_kb",
    "Autograder peak memory consumption in KB",
    ["language"],
    buckets=[1024, 4096, 16384, 65536, 131072, 262144, 524288]
)

# 4. WebSocket QoS & Concurrent Interactive IDEs
active_ws_connections = Gauge(
    "polyglot_active_ws_connections",
    "Current active interactive WebSocket code terminals",
    ["tenant_id"]
)

# 5. Financial Metering & Credit Burn
tenant_credits_remaining = Gauge(
    "polyglot_tenant_credits_remaining",
    "Current compute credits remaining for tenant",
    ["tenant_id"]
)

# 6. Exam Anti-Cheat Security Telemetry
exam_blur_strikes_total = Counter(
    "polyglot_exam_blur_strikes_total",
    "Anti-cheat window focus blur and tab-switch strike count",
    ["exam_id", "tenant_id"]
)


@router.get("/metrics", response_class=PlainTextResponse)
def metrics():
    """Prometheus scrape endpoint."""
    return prometheus_client.generate_latest()
