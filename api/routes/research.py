import asyncio
import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from cache import cache_key, get as cache_get, set as cache_set
from scrapers import mercari, yahoo, amazon, reddit, youtube

router = APIRouter()

SCRAPERS = {
    "mercari": mercari.search,
    "yahoo": yahoo.search,
    "amazon": amazon.search,
    "reddit": reddit.search,
    "youtube": youtube.search,
}


@router.get("/research/stream")
async def research_stream(q: str, platforms: str = "mercari,yahoo,amazon,reddit,youtube"):
    selected = [p.strip() for p in platforms.split(",") if p.strip() in SCRAPERS]

    async def generate():
        for platform in selected:
            key = cache_key(platform, q, {})
            cached_data = cache_get(key)
            if cached_data is not None:
                result = {
                    "platform": platform,
                    "status": "ok",
                    "cached": True,
                    "query": q,
                    "items": cached_data,
                    "error": None,
                }
                yield f"data: {json.dumps(result, ensure_ascii=False)}\n\n"
                continue

            try:
                items = await asyncio.wait_for(SCRAPERS[platform](q), timeout=45.0)
                cache_set(key, items)
                result = {
                    "platform": platform,
                    "status": "ok",
                    "cached": False,
                    "query": q,
                    "items": items,
                    "error": None,
                }
            except asyncio.TimeoutError:
                result = {
                    "platform": platform,
                    "status": "timeout",
                    "cached": False,
                    "query": q,
                    "items": [],
                    "error": "Timeout after 45s",
                }
            except Exception as e:
                result = {
                    "platform": platform,
                    "status": "error",
                    "cached": False,
                    "query": q,
                    "items": [],
                    "error": str(e),
                }
            yield f"data: {json.dumps(result, ensure_ascii=False)}\n\n"

        yield "event: done\ndata: {}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
