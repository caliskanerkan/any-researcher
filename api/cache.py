import hashlib
import json
import os

import redis as redis_lib

_r: redis_lib.Redis | None = None

TTL = 2700  # 45 minutes


def _client() -> redis_lib.Redis:
    global _r
    if _r is None:
        url = os.getenv("REDIS_URL", "redis://localhost:6379")
        _r = redis_lib.from_url(url, decode_responses=True)
    return _r


def cache_key(platform: str, query: str, params: dict) -> str:
    raw = f"{platform}:{query.lower().strip()}:{sorted(params.items())}"
    return hashlib.sha256(raw.encode()).hexdigest()


def get(key: str) -> list | None:
    try:
        val = _client().get(key)
        return json.loads(val) if val else None
    except Exception:
        return None


def set(key: str, data: list) -> None:
    try:
        _client().setex(key, TTL, json.dumps(data, ensure_ascii=False))
    except Exception:
        pass
