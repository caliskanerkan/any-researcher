#!/usr/bin/env python3
"""
Amazon Japan Research Helper
Usage: python3 amazon_japan_research.py "query" --max 10
Outputs JSON: [{asin, title, url, price_jpy, original_price_jpy, seller, availability, rating, review_count}]
"""
import argparse
import json
import re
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
    "Accept-Language": "ja-JP,ja;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)


def search_amazon_jp(query: str, max_results: int = 10, delay: float = 2.0) -> list:
    """Search Amazon Japan and return product listings."""
    encoded_query = urllib.parse.quote(query)
    url = f"https://www.amazon.co.jp/s?k={encoded_query}&language=ja_JP"

    try:
        resp = SESSION.get(url, timeout=15)
        resp.raise_for_status()
        resp.encoding = "utf-8"
    except requests.RequestException as e:
        print(f"Request failed: {e}", file=sys.stderr)
        print(f"Manual search: https://www.amazon.co.jp/s?k={encoded_query}", file=sys.stderr)
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    
    # Detect CAPTCHA
    if "captcha" in resp.url.lower() or "robot" in resp.text.lower()[:500]:
        print("CAPTCHA detected. Try again later or use --delay 5", file=sys.stderr)
        return []

    results = []
    items = soup.select('[data-asin]:not([data-asin=""])')

    for item in items:
        if len(results) >= max_results:
            break
        try:
            result = _parse_item(item)
            if result:
                results.append(result)
        except Exception:
            continue

    time.sleep(delay)
    return results


def _parse_item(item) -> dict | None:
    """Extract product data from a search result card."""
    asin = item.get("data-asin", "")
    if not asin or len(asin) != 10:
        return None

    # Title
    title_el = item.select_one("h2 a span, h2 span")
    title = title_el.get_text(strip=True) if title_el else ""
    if not title:
        return None

    # URL
    link_el = item.select_one("h2 a")
    url = f"https://www.amazon.co.jp/dp/{asin}"
    if link_el and link_el.get("href"):
        href = link_el["href"]
        if href.startswith("/"):
            url = f"https://www.amazon.co.jp{href}"

    # Price
    price = _extract_price(item, [
        ".a-price .a-offscreen",
        ".a-price-whole",
        "[data-a-price]",
    ])
    
    # Original (struck-through) price
    original_price = _extract_price(item, [
        ".a-text-strike .a-offscreen",
        ".a-text-price .a-offscreen",
    ])

    # Seller — check if sold by Amazon
    sold_by = ""
    seller_el = item.select_one("[aria-label*='Amazon'], .s-sold-by")
    if seller_el:
        sold_by = seller_el.get_text(strip=True)
    elif "Amazon.co.jp" in item.get_text():
        sold_by = "Amazon.co.jp"

    # Availability
    avail_el = item.select_one(".a-color-success, [class*='availability']")
    availability = avail_el.get_text(strip=True) if avail_el else "不明"

    # Rating
    rating_el = item.select_one(".a-icon-star-small .a-icon-alt, .a-star-rating")
    rating = ""
    if rating_el:
        rating_text = rating_el.get_text(strip=True)
        match = re.search(r"[\d.]+", rating_text)
        rating = match.group() if match else ""

    # Review count
    review_el = item.select_one("a[href*='reviews'] span, .a-size-base.s-underline-text")
    review_count = 0
    if review_el:
        review_text = review_el.get_text(strip=True).replace(",", "")
        digits = "".join(c for c in review_text if c.isdigit())
        review_count = int(digits) if digits else 0

    return {
        "asin": asin,
        "title": title,
        "url": url,
        "price_jpy": price,
        "original_price_jpy": original_price,
        "seller": sold_by,
        "availability": availability,
        "rating": rating,
        "review_count": review_count,
    }


def _extract_price(item, selectors: list) -> int:
    """Try multiple selectors to extract a JPY price."""
    for sel in selectors:
        el = item.select_one(sel)
        if el:
            text = el.get_text(strip=True).replace(",", "").replace("¥", "").replace("￥", "")
            digits = "".join(c for c in text if c.isdigit())
            if digits:
                return int(digits)
    return 0


def main():
    parser = argparse.ArgumentParser(description="Amazon Japan Research")
    parser.add_argument("query", help="Search query (English or Japanese)")
    parser.add_argument("--max", type=int, default=10, help="Max results (default: 10)")
    parser.add_argument("--delay", type=float, default=2.0, help="Delay after request (seconds)")
    args = parser.parse_args()

    results = search_amazon_jp(args.query, args.max, args.delay)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
