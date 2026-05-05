#!/usr/bin/env python3
"""
Reddit Research Helper
Usage: python3 reddit_research.py "query" --max 10 --subreddits japanlife,JapanTravelTips [--comments 5] [--min-score 1] [--queries "q1,q2"]
Outputs JSON: [{id, title, url, subreddit, score, num_comments, text, created, top_comments}]
Uses Reddit's public JSON API — no authentication required.
"""
import argparse
import json
import sys
import time
import urllib.parse

try:
    import requests
except ImportError:
    print("Missing dependency. Run: pip3 install requests", file=sys.stderr)
    sys.exit(1)

HEADERS = {
    "User-Agent": "any-researcher/1.0 (research tool)",
}

BASE_URL = "https://www.reddit.com"


def fetch_comments(post_id: str, subreddit: str, top_n: int = 5) -> list[dict]:
    """Fetch top comments for a post via public JSON API."""
    url = f"{BASE_URL}/r/{subreddit}/comments/{post_id}.json"
    params = {"limit": 50, "sort": "top", "depth": 1}
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        return []

    comments = []
    # data[1] = comment listing
    if len(data) < 2:
        return []
    children = data[1].get("data", {}).get("children", [])
    for child in children:
        c = child.get("data", {})
        kind = child.get("kind", "")
        if kind != "t1":  # skip "more" entries
            continue
        body = c.get("body", "")
        if not body or body in ("[deleted]", "[removed]"):
            continue
        score = c.get("score", 0)
        author = c.get("author", "")
        import datetime
        created_utc = c.get("created_utc", 0)
        created_str = ""
        if created_utc:
            dt = datetime.datetime.fromtimestamp(created_utc, tz=datetime.timezone.utc)
            created_str = dt.strftime("%Y-%m-%d")
        comments.append({"author": author, "score": score, "text": body, "created": created_str})
        if len(comments) >= top_n:
            break
    return comments


def search_reddit(
    query: str,
    subreddits: list[str] | None = None,
    max_results: int = 10,
    sort: str = "relevance",
    time_filter: str = "year",
    delay: float = 1.0,
    fetch_top_comments: int = 0,
    min_score: int = 0,
    pages: int = 1,
) -> list:
    """Search Reddit using the public JSON API with pagination support."""
    if subreddits:
        sub_path = "+".join(subreddits)
        search_url = f"{BASE_URL}/r/{sub_path}/search.json"
        restrict = "1"
    else:
        search_url = f"{BASE_URL}/search.json"
        restrict = None

    results = []
    seen_ids: set[str] = set()
    after = None
    per_page = 25  # Reddit search caps at 25 per page

    for page_num in range(pages):
        if len(results) >= max_results:
            break

        params: dict = {
            "q": query,
            "limit": per_page,
            "sort": sort,
            "t": time_filter,
        }
        if restrict:
            params["restrict_sr"] = restrict
        if after:
            params["after"] = after

        try:
            resp = requests.get(search_url, params=params, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            print(f"Request failed (page {page_num+1}): {e}", file=sys.stderr)
            if page_num == 0:
                encoded = urllib.parse.quote(query)
                print(f"Manual search: https://www.reddit.com/search/?q={encoded}", file=sys.stderr)
            break
        except json.JSONDecodeError:
            print("Failed to parse Reddit API response", file=sys.stderr)
            break

        listing = data.get("data", {})
        after = listing.get("after")  # cursor for next page
        posts = listing.get("children", [])

        for post in posts:
            if len(results) >= max_results:
                break
            try:
                post_data = post.get("data", {})
                result = _parse_post(post_data)
                if not result:
                    continue
                if result["id"] in seen_ids:
                    continue
                if result["score"] < min_score:
                    continue
                seen_ids.add(result["id"])
                if fetch_top_comments > 0:
                    time.sleep(delay)
                    result["top_comments"] = fetch_comments(
                        result["id"], result["subreddit"], fetch_top_comments
                    )
                else:
                    result["top_comments"] = []
                results.append(result)
            except Exception:
                continue

        if not after or not posts:
            break  # no more pages

        time.sleep(delay)

    return results


def _parse_post(post: dict) -> dict | None:
    """Parse a single Reddit post."""
    post_id = post.get("id", "")
    if not post_id:
        return None

    title = post.get("title", "")
    subreddit = post.get("subreddit", "")
    score = post.get("score", 0)
    num_comments = post.get("num_comments", 0)
    permalink = post.get("permalink", "")
    created_utc = post.get("created_utc", 0)

    # Post body text (selftext for text posts, empty for link posts)
    text = post.get("selftext", "")
    if text == "[deleted]" or text == "[removed]":
        text = ""
    text = text[:3000]  # Keep enough context

    # External URL (for link posts)
    post_url = post.get("url", "")
    reddit_url = f"https://www.reddit.com{permalink}" if permalink else ""

    # Format creation date
    import datetime
    created_str = ""
    if created_utc:
        dt = datetime.datetime.fromtimestamp(created_utc, tz=datetime.timezone.utc)
        created_str = dt.strftime("%Y-%m-%d")

    if not title:
        return None

    # Flair (sometimes contains useful category info)
    flair = post.get("link_flair_text", "") or post.get("author_flair_text", "") or ""

    return {
        "id": post_id,
        "title": title,
        "url": reddit_url,
        "subreddit": subreddit,
        "score": score,
        "num_comments": num_comments,
        "text": text,
        "flair": flair,
        "created": created_str,
        "link_url": post_url if post_url != reddit_url else "",
    }


def search_multi(queries: list[str], **kwargs) -> list[dict]:
    """Run multiple queries and merge results, deduplicating by post ID."""
    seen: set[str] = set()
    all_results = []
    for i, q in enumerate(queries):
        print(f"[{i+1}/{len(queries)}] Searching: {q!r}", file=sys.stderr)
        results = search_reddit(q, **kwargs)
        added = 0
        for r in results:
            if r["id"] not in seen:
                seen.add(r["id"])
                all_results.append(r)
                added += 1
        print(f"  → {added} new results (total: {len(all_results)})", file=sys.stderr)
        time.sleep(kwargs.get("delay", 1.0))
    return all_results


def main():
    parser = argparse.ArgumentParser(description="Reddit Research")
    parser.add_argument("query", help="Arama sorgusu (virgülle birden fazla: 'q1,q2')")
    parser.add_argument("--max", type=int, default=10, help="Her sorgu için max sonuç (default: 10)")
    parser.add_argument(
        "--subreddits",
        type=str,
        default="",
        help="Virgülle subreddit (ör: japanlife,JapanTravelTips)",
    )
    parser.add_argument(
        "--sort",
        choices=["relevance", "new", "top", "comments"],
        default="relevance",
        help="Sıralama",
    )
    parser.add_argument(
        "--time",
        choices=["all", "year", "month", "week", "day"],
        default="year",
        dest="time_filter",
        help="Zaman filtresi (default: year — son 1 yıl)",
    )
    parser.add_argument(
        "--comments",
        type=int,
        default=0,
        dest="fetch_top_comments",
        help="Her post için çekilecek en iyi yorum sayısı (default: 0=yok)",
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=0,
        dest="min_score",
        help="Minimum upvote skoru (default: 0)",
    )
    parser.add_argument("--delay", type=float, default=1.0, help="İstekler arası bekleme (saniye)")
    parser.add_argument(
        "--pages",
        type=int,
        default=2,
        help="Her sorgu için sayfa sayısı — her sayfa 25 sonuç (default: 2 = 50 aday)",
    )
    args = parser.parse_args()

    subreddits = [s.strip() for s in args.subreddits.split(",") if s.strip()] if args.subreddits else None
    queries = [q.strip() for q in args.query.split("|") if q.strip()]

    kwargs = dict(
        subreddits=subreddits,
        max_results=args.max,
        sort=args.sort,
        time_filter=args.time_filter,
        delay=args.delay,
        fetch_top_comments=args.fetch_top_comments,
        min_score=args.min_score,
        pages=args.pages,
    )

    if len(queries) > 1:
        results = search_multi(queries, **kwargs)
    else:
        results = search_reddit(queries[0], **kwargs)

    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
