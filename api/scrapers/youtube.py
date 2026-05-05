"""YouTube research scraper module — wraps yt_research.py."""
import asyncio
import json
import subprocess
import sys
import os

_ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
_SCRIPT = os.path.join(_ROOT, "yt_research.py")
_PYTHON = sys.executable


def _sync_search(query: str) -> list[dict]:
    result = subprocess.run(
        [_PYTHON, _SCRIPT, query, "--max", "8"],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=_ROOT,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr[:500])

    raw: list[dict] = json.loads(result.stdout)
    return [
        {
            "id": r.get("id", ""),
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "description": (r.get("description") or "")[:500],
            "metadata": {
                "duration": r.get("duration"),
            },
        }
        for r in raw
    ]


async def search(query: str) -> list[dict]:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _sync_search, query)
