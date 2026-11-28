import re
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from typing import List, Dict, Any, Tuple
from database import init_db, insert_or_update_product

# Permitted practice website specifically designed for web scraping practice
BASE_URL = "http://books.toscrape.com/"
CATALOGUE_URL = "http://books.toscrape.com/catalogue/page-{page}.html"

HEADERS = {
    "User-Agent": "MarketResearchBot/1.0 (Educational Scraping Practice; Respectful Bot)"
}


def clean_price(price_str: str) -> float:
    """
    Extracts a numeric float value from currency string (e.g., '£51.77' or 'Â£51.77' -> 51.77).
    """
    match = re.search(r"(\d+\.\d+|\d+)", price_str)
    if match:
        return float(match.group(1))
    return 0.0


def scrape_page(page_number: int, session: requests.Session) -> Tuple[List[Dict[str, Any]], bool]:
    """
    Scrapes a single page of Books to Scrape.
    Returns a list of extracted book dictionaries and a boolean indicating if page was valid.
    """
    url = CATALOGUE_URL.format(page=page_number)
    books: List[Dict[str, Any]] = []

    try:
        response = session.get(url, headers=HEADERS, timeout=10)
        
        # Check for 404 or end of pages
        if response.status_code == 404:
            print(f"[Info] Page {page_number} not found (reached the end).")
            return books, False

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        product_cards = soup.find_all("article", class_="product_pod")

        if not product_cards:
            return books, False

        for card in product_cards:
            try:
                # 1. Product Name
                title_tag = card.h3.find("a")
                name = title_tag.get("title", "").strip() or title_tag.get_text(strip=True)

                # 2. Product URL (absolute)
                rel_url = title_tag.get("href", "").strip()
                # Relative URL format on catalogue pages is usually like 'a-light-in-the-attic_1000/index.html'
                product_url = urljoin("http://books.toscrape.com/catalogue/", rel_url)

                # 3. Product Price
                price_tag = card.find("p", class_="price_color")
                price_text = price_tag.get_text(strip=True) if price_tag else "0.0"
                price = clean_price(price_text)

                # 4. Availability Status
                avail_tag = card.find("p", class_="instock availability")
                availability = avail_tag.get_text(strip=True) if avail_tag else "Unknown"

                if name and product_url:
                    books.append({
                        "name": name,
                        "price": price,
                        "availability": availability,
                        "product_url": product_url
                    })
            except Exception as item_err:
                # Log item parsing error without stopping the whole scraper
                print(f"[Warning] Skipped an item due to parsing error: {item_err}")
                continue

        return books, True

    except requests.exceptions.Timeout:
        print(f"[Error] Request timed out while accessing page {page_number}.")
        return books, False
    except requests.exceptions.ConnectionError:
        print(f"[Error] Failed to connect to {url}. Please check your internet connection.")
        return books, False
    except requests.exceptions.HTTPError as http_err:
        print(f"[Error] HTTP error on page {page_number}: {http_err}")
        return books, False
    except Exception as err:
        print(f"[Error] Unexpected error on page {page_number}: {err}")
        return books, False


def scrape_books(target_count: int = 40, delay_seconds: float = 1.0) -> Dict[str, Any]:
    """
    Scrapes Books to Scrape until target_count products are collected.
    Respects rate limits with delay_seconds.
    Saves products into SQLite database while avoiding duplicates.
    """
    init_db()
    session = requests.Session()

    print(f"\n==================================================")
    print(f"🚀 Starting Scraper for Books to Scrape")
    print(f"🎯 Target Records: {target_count} products")
    print(f"⏱️ Delay between requests: {delay_seconds} second(s)")
    print(f"==================================================")

    page = 1
    total_scraped = 0
    total_inserted = 0
    total_updated = 0
    collected_products: List[Dict[str, Any]] = []

    start_time = time.time()

    while total_scraped < target_count:
        print(f"[*] Scraping Page {page}...")
        books, valid = scrape_page(page, session)

        if not valid or not books:
            print(f"[!] Stopping scrape: No more products or error on page {page}.")
            break

        for book in books:
            status = insert_or_update_product(
                name=book["name"],
                price=book["price"],
                availability=book["availability"],
                product_url=book["product_url"]
            )
            if status == "inserted":
                total_inserted += 1
            elif status == "updated":
                total_updated += 1

            collected_products.append(book)
            total_scraped += 1

            if total_scraped >= target_count:
                break

        print(f"[✓] Page {page} completed: {len(books)} books found. Total collected so far: {total_scraped}")

        if total_scraped < target_count:
            # Respect rate limit before next page request
            time.sleep(delay_seconds)
            page += 1

    elapsed = round(time.time() - start_time, 2)
    print(f"\n==================================================")
    print(f"✅ Scraping Finished in {elapsed} seconds!")
    print(f"📦 Total Scraped:  {total_scraped}")
    print(f"🆕 Newly Inserted: {total_inserted}")
    print(f"🔄 Updated/Seen:   {total_updated}")
    print(f"==================================================\n")

    return {
        "total_scraped": total_scraped,
        "newly_inserted": total_inserted,
        "updated": total_updated,
        "elapsed_seconds": elapsed,
        "products": collected_products
    }


if __name__ == "__main__":
    # Test run directly
    result = scrape_books(target_count=40, delay_seconds=1.0)

