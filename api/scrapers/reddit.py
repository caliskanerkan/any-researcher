"""Reddit scraper module — wraps reddit_research.py logic."""
import asyncio
import sys
import os

# Root scripts directory is one level up
_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.abspath(_ROOT))

from reddit_research import search_multi  # type: ignore


def _build_queries(query: str) -> list[str]:
    q = query.strip()
    return [
        f"{q} japan price",
        f"buy {q} japan",
        f"{q} secondhand japan",
        f"{q} hard off book off",
        f"{q} akihabara",
        f"{q} mercari japan",
        f"{q} megathread",
        f"{q} worth buying japan",
    ]


def _sync_search(query: str) -> list[dict]:
    queries = _build_queries(query)
    raw = search_multi(
        queries,
        subreddits=["japanlife", "JapanTravelTips", "japanfinance",
                    "RetroGameCollect", "Gameboy", "nintendo",
                    "hardwareswap", "BuyItForLife"],
        max_results=10,
        sort="relevance",
        time_filter="year",
        delay=0.8,
        fetch_top_comments=3,
        min_score=1,
        pages=2,
    )
    return [
        {
            "id": r["id"],
            "title": r["title"],
            "url": r["url"],
            "description": (r.get("text") or "")[:500],
            "metadata": {
                "subreddit": r.get("subreddit"),
                "score": r.get("score"),
                "num_comments": r.get("num_comments"),
                "created": r.get("created"),
                "top_comments": r.get("top_comments", []),
            },
        }
        for r in raw
    ]


async def search(query: str) -> list[dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search, query)
