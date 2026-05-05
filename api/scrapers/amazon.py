"""Amazon Japan scraper module — wraps amazon_japan_research.py."""
import asyncio
import sys
import os

_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.abspath(_ROOT))

from amazon_japan_research import search_amazon  # type: ignore


def _sync_search(query: str) -> list[dict]:
    raw = search_amazon(query, max_results=15)
    return [
        {
            "id": r.get("asin", ""),
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "price_jpy": r.get("price_jpy") or 0,
            "original_price_jpy": r.get("original_price_jpy"),
            "availability": r.get("availability", ""),
            "seller": r.get("seller", ""),
            "metadata": {
                "rating": r.get("rating"),
                "review_count": r.get("review_count"),
            },
        }
        for r in raw
    ]


async def search(query: str) -> list[dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search, query)
