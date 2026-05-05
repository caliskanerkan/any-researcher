"""Yahoo Auctions Japan scraper module — wraps yahoo_auction_research.py."""
import asyncio
import sys
import os

_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.abspath(_ROOT))

from yahoo_auction_research import search_auctions  # type: ignore


def _sync_search(query: str) -> list[dict]:
    raw = search_auctions(query, max_results=15, status="all")
    return [
        {
            "id": r.get("id", ""),
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "price_jpy": r.get("current_price_jpy") or 0,
            "condition": "新品" if r.get("is_new") else "中古",
            "metadata": {
                "buy_now_price_jpy": r.get("buy_now_price_jpy"),
                "bid_count": r.get("bid_count"),
                "free_shipping": r.get("free_shipping"),
                "end_time": r.get("end_time"),
            },
        }
        for r in raw
    ]


async def search(query: str) -> list[dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search, query)
