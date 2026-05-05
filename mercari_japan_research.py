#!/usr/bin/env python3
"""
Mercari Japan Research Helper (Playwright-based)
Usage: python3 mercari_japan_research.py "query" --max 10 --status active|sold|all
Outputs JSON: [{id, title, url, price_jpy, sold, image_url}]

Requirements:
  python3.13 -m pip install playwright --break-system-packages
  python3.13 -m playwright install chromium
"""
import argparse
import json
import re
import sys
import urllib.parse

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
except ImportError:
    print(
        "Playwright kurulu değil. Kurmak için:\n"
        "  python3.13 -m pip install playwright --break-system-packages\n"
        "  python3.13 -m playwright install chromium",
        file=sys.stderr,
    )
    sys.exit(1)

BASE_URL = "https://jp.mercari.com/search"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


def build_url(query: str, status: str) -> str:
    encoded = urllib.parse.quote(query)
    if status == "sold":
        return f"{BASE_URL}?keyword={encoded}&status=sold_out"
    elif status == "active":
        return f"{BASE_URL}?keyword={encoded}&status=on_sale"
    else:
        return f"{BASE_URL}?keyword={encoded}"


def parse_jpy_from_aria(aria_label: str) -> int:
    """Extract JPY price from aria-label like '商品名の画像 1,234円 TRY...'"""
    m = re.search(r"([\d,]+)円", aria_label)
    if m:
        return int(m.group(1).replace(",", ""))
    return 0


def search_mercari(query: str, max_results: int = 10, status: str = "all") -> list:
    url = build_url(query, status)
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            user_agent=USER_AGENT,
            locale="ja-JP",
        )
        page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Wait for items to load (skeleton → real content)
        try:
            page.wait_for_function(
                "document.querySelectorAll('a[href*=\"/item/\"]').length > 0",
                timeout=20000,
            )
        except PWTimeout:
            print("Timeout: Sayfada ürün bulunamadı.", file=sys.stderr)
            browser.close()
            return []

        links = page.locator("a[href*='/item/']").all()

        for link in links[:max_results]:
            try:
                href = link.get_attribute("href") or ""
                if not href:
                    continue
                if not href.startswith("http"):
                    href = f"https://jp.mercari.com{href}"

                # Item ID from href like /item/m12345678
                item_id = href.rstrip("/").split("/item/")[-1].split("?")[0]

                # Title from span[data-testid="thumbnail-item-name"]
                name_el = link.locator("[data-testid='thumbnail-item-name']")
                title = ""
                try:
                    title = name_el.inner_text(timeout=1000).strip()
                except Exception:
                    pass

                # Price from aria-label on inner merItemThumbnail div
                thumb = link.locator(".merItemThumbnail, [id^='m']")
                aria = ""
                try:
                    aria = thumb.get_attribute("aria-label", timeout=1000) or ""
                except Exception:
                    pass

                price_jpy = parse_jpy_from_aria(aria)

                # Sold status: check for sold overlay
                is_sold = False
                try:
                    sold_el = link.locator("[class*='sold'], [itemtype*='SOLD'], [aria-label*='売り切れ']")
                    is_sold = sold_el.count() > 0
                except Exception:
                    pass

                # Thumbnail image
                img_el = link.locator("img")
                image_url = ""
                try:
                    image_url = img_el.get_attribute("src", timeout=500) or ""
                except Exception:
                    pass

                if not title and not item_id:
                    continue

                results.append(
                    {
                        "id": item_id,
                        "title": title,
                        "url": href,
                        "price_jpy": price_jpy,
                        "sold": is_sold,
                        "image_url": image_url,
                    }
                )
            except Exception:
                continue

        browser.close()

    return results


def main():
    parser = argparse.ArgumentParser(description="Mercari Japan Research (Playwright)")
    parser.add_argument("query", help="Arama sorgusu (Japonca veya İngilizce)")
    parser.add_argument("--max", type=int, default=10, help="Maksimum sonuç sayısı (default: 10)")
    parser.add_argument(
        "--status",
        choices=["all", "active", "sold"],
        default="all",
        help="Filtre: active=satışta, sold=satılmış, all=hepsi",
    )
    args = parser.parse_args()

    results = search_mercari(args.query, args.max, args.status)
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
