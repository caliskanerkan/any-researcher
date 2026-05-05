from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter()


@router.get("/health")
async def health():
    from cache import _client
    redis_ok = "ok"
    try:
        _client().ping()
    except Exception:
        redis_ok = "error"
    return JSONResponse({"status": "ok", "redis": redis_ok})
