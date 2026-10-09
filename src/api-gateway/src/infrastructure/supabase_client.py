import os
from supabase import create_client, Client

_url = os.getenv("SUPABASE_URL")
_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
_client: Client | None = None


def get_client() -> Client:
    global _client
    if _client is None:
        if not _url or not _key:
            raise RuntimeError(
                "SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set"
            )
        _client = create_client(_url, _key)
    return _client


def get_one(table: str, filters: list[tuple[str, object]]) -> dict | None:
    result = get_client().table(table).select("*")
    for col, val in filters:
        result = result.eq(col, val)
    result = result.limit(1).execute()
    return result.data[0] if result.data else None
