import os
from infrastructure.local_supabase_client import LocalSupabaseClient

_url = os.getenv("SUPABASE_URL", "")
_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
_use_local = os.getenv("USE_LOCAL_DB", "").lower() in ("true", "1", "yes") or _url in ("", "local")
_client = None


def get_client():
    global _client
    if _client is not None:
        return _client

    if _use_local:
        print("[*] Operating in 100% LOCAL Database Mode (SQLite / offline).")
        _client = LocalSupabaseClient()
        return _client

    try:
        from supabase import create_client
        if not _url or not _key:
            raise ValueError("No SUPABASE_URL configured")
        _client = create_client(_url, _key)
        # Fast health test to ensure it is not paused
        _client.table("pod_catalog").select("id").limit(1).execute()
        return _client
    except Exception as e:
        print(f"[!] Warning: Could not connect to remote Supabase ({e}). Falling back to LOCAL Database Mode.")
        _client = LocalSupabaseClient()
        return _client


def get_one(table: str, filters: list[tuple[str, object]]) -> dict | None:
    result = get_client().table(table).select("*")
    for col, val in filters:
        result = result.eq(col, val)
    result = result.limit(1).execute()
    return result.data[0] if result.data else None
