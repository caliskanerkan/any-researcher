#!/usr/bin/env python3
"""
Yahoo Japan Auctions Research Helper
Usage: python3 yahoo_auction_research.py "query" --max 10 --status all
Outputs JSON: [{id, title, url, current_price, buy_now_price, condition, bid_count, end_time, seller_rating}]
"""
import argparse
import json
import sys
import time
import urllib.parse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependencies. Run: pip3 install requests beautifulsoup4", file=sys.stderr)
    sys.exit(1)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "ja,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

CONDITION_MAP = {
    "新品": "新品 (new)",
    "未使用": "未使用 (unused)",
    "未使用に近い": "未使用に近い (like new)",
    "目立った傷や汚れなし": "美品 (very good)",
    "やや傷や汚れあり": "良品 (good)",
    "傷や汚れあり": "中古 (used)",
    "全体的に状態が悪い": "ジャンク (junk)",
}


def search_auctions(query: str, max_results: int = 10, status: str = "all") -> list:
    """Search Yahoo Japan Auctions and return structured results."""
    encoded_query = urllib.parse.quote(query)

    # closed = tamamlanmış satışlar (en güvenilir fiyat)
    if status == "closed":
        url = (
            f"https://auctions.yahoo.co.jp/search/search"
            f"?p={encoded_query}&n={max_results}&s1=end&o1=d&b=1&mode=2"
        )
    else:
        url = (
            f"https://auctions.yahoo.co.jp/search/search"
            f"?p={encoded_query}&n={max_results}&s1=bids&o1=d"
        )

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        resp.encoding = "utf-8"
    except requests.RequestException as e:
        print(f"Request failed: {e}", file=sys.stderr)
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    results = []

    # Yahoo Auctions uses li.Product as item container
    items = soup.select("li.Product")
    if not items:
        items = soup.select(".Products__items li, [data-auction-id]")

    for item in items[:max_results]:
        try:
            result = _parse_item(item)
            if result:
                results.append(result)
        except Exception:
            continue

    return results


def _parse_item(item) -> dict | None:
    """Extract data from a single li.Product element."""
    # Title link — data attributes carry all key info
    link = item.select_one("a.Product__titleLink")
    if not link:
        link = item.select_one(".Product__title a")
    if not link:
        return None

    # Prefer data-auction-* attributes (most reliable)
    auction_id = link.get("data-auction-id", "")
    title = link.get("data-auction-title") or link.get("title") or link.get_text(strip=True)
    url = link.get("href", "")
    if url and not url.startswith("http"):
        url = f"https:{url}"

    # Current price from data attribute (no comma parsing needed)
    current_price = 0
    raw_price = link.get("data-auction-price", "")
    if raw_price and raw_price.isdigit():
        current_price = int(raw_price)
    else:
        price_el = item.select_one(".Product__priceValue")
        current_price = _parse_price(price_el.get_text(strip=True) if price_el else "")

    # Buy now price 即決
    buy_now_price = 0
    buy_el = item.select_one(".Product__bid--buynow, .Product__buynow")
    if buy_el:
        buy_now_price = _parse_price(buy_el.get_text(strip=True))

    # Bid count
    bid_count = 0
    bid_el = item.select_one(".Product__bid")
    if bid_el:
        digits = "".join(c for c in bid_el.get_text(strip=True) if c.isdigit())
        bid_count = int(digits) if digits else 0

    # Free shipping flag
    free_shipping = bool(item.select_one(".Product__icon--freeShipping"))

    # End time
    time_el = item.select_one(".Product__time")
    end_time = time_el.get_text(strip=True) if time_el else ""

    # New item flag
    is_new = bool(item.select_one(".Product__icon--new"))

    if not title or not url:
        return None

    return {
        "id": auction_id,
        "title": title,
        "url": url,
        "current_price_jpy": current_price,
        "buy_now_price_jpy": buy_now_price,
        "bid_count": bid_count,
        "free_shipping": free_shipping,
        "is_new": is_new,
        "end_time": end_time,
    }


def _parse_price(text: str) -> int:
    """Extract integer JPY price from text like '¥1,234' or '1,234円'."""
    digits = "".join(c for c in text if c.isdigit())
    return int(digits) if digits else 0


def main():
    parser = argparse.ArgumentParser(description="Yahoo Japan Auctions Research")
    parser.add_argument("query", help="Search query (Japanese or English)")
    parser.add_argument("--max", type=int, default=10, help="Max results (default: 10)")
    parser.add_argument(
        "--status",
        choices=["all", "active", "closed"],
        default="all",
        help="Filter by auction status",
    )
    args = parser.parse_args()

    results = search_auctions(args.query, args.max, args.status)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
