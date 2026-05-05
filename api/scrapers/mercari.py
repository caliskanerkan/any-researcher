"""Mercari Japan scraper module — wraps mercari_japan_research.py (Playwright)."""
import asyncio
import sys
import os

_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.abspath(_ROOT))

from mercari_japan_research import search_mercari  # type: ignore


def _sync_search(query: str) -> list[dict]:
    raw = search_mercari(query, max_results=15, status="all")
    return [
        {
            "id": r.get("id", ""),
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "price_jpy": r.get("price_jpy") or 0,
            "image_url": r.get("image_url"),
            "metadata": {
                "sold": r.get("sold", False),
            },
        }
        for r in raw
    ]


async def search(query: str) -> list[dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search, query)
