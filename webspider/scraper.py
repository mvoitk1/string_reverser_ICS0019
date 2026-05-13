import json
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urljoin, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup

from database import save_to_db


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "products.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
SEEN_PRODUCT_LINKS = set()
SESSION = requests.Session()
SESSION.headers.update(HEADERS)
CATEGORY_URLS = {
    "appliances": "https://www.euronics.ee/kodumasinad",
    "tvs": "https://www.euronics.ee/tv/televiisorid",
    "phones": "https://www.euronics.ee/telefonid/nutitelefonid/nutitelefonid",
}
DEFAULT_CATEGORY = "appliances"
DEFAULT_MIN_PAGES = 5
DEFAULT_MIN_PRODUCTS = 150
DEFAULT_KEYWORD = ""


def clean_text(value):
    return " ".join(value.split()) if value else ""


def matches_keyword(title, keyword):
    normalized_keyword = clean_text(keyword).lower()
    if not normalized_keyword:
        return True
    return normalized_keyword in title.lower()


def save_results(items):
    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(items, file, ensure_ascii=False, indent=2)


def fetch_page(url):
    response = SESSION.get(url, timeout=30)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def extract_cards(soup):
    return soup.select("article.product-card")


def extract_title(card):
    title_tag = card.select_one(".product-card__title")
    return clean_text(title_tag.get_text(" ", strip=True)) if title_tag else ""


def extract_price(card):
    raw_price = clean_text(card.get("data-product-price", ""))
    if not raw_price:
        return None

    try:
        return float(raw_price.replace(",", "."))
    except ValueError:
        return None


def extract_picture_href(card):
    image_tag = card.select_one("img.product-card__image")
    if not image_tag:
        return ""

    candidate = image_tag.get("src") or image_tag.get("data-src") or ""
    return urljoin("https://www.euronics.ee", candidate)


def extract_product_link(card):
    link_tag = card.select_one("a.product_name[href]")
    if not link_tag:
        return None
    return urljoin("https://www.euronics.ee", link_tag["href"])


def extract_next_filter_token(soup):
    token_holder = soup.select_one("[data-new-filter]")
    if not token_holder:
        return None
    return token_holder.get("data-new-filter")


def build_next_page_url(current_url, filter_token):
    parsed = urlparse(current_url)
    query = parse_qs(parsed.query)
    query["f"] = [filter_token]
    new_query = urlencode(query, doseq=True)
    return urlunparse(parsed._replace(query=new_query))


def scrape_page(
    url,
    page_number,
    all_items=[],
    min_pages=DEFAULT_MIN_PAGES,
    min_products=DEFAULT_MIN_PRODUCTS,
    keyword=DEFAULT_KEYWORD,
):
    soup = fetch_page(url)
    cards = extract_cards(soup)
    initial_count = len(all_items)

    for card in cards:
        product_link = extract_product_link(card)
        if not product_link or product_link in SEEN_PRODUCT_LINKS:
            continue

        title = extract_title(card)
        price = extract_price(card)
        picture_href = extract_picture_href(card)

        if not title or price is None or not matches_keyword(title, keyword):
            continue

        SEEN_PRODUCT_LINKS.add(product_link)
        all_items.append(
            {
                "Title": title,
                "Price": price,
                "Picture href": picture_href,
            }
        )

    found_new_items = len(all_items) > initial_count
    next_token = extract_next_filter_token(soup)
    should_continue = found_new_items and next_token and (
        page_number < min_pages or len(all_items) < min_products
    )

    if should_continue:
        next_url = build_next_page_url(url, next_token)
        return scrape_page(
            next_url,
            page_number + 1,
            all_items,
            min_pages=min_pages,
            min_products=min_products,
            keyword=keyword,
        )

    return all_items


def get_category_options():
    return [
        {"value": "appliances", "label": "Kodumasinad", "url": CATEGORY_URLS["appliances"]},
        {"value": "tvs", "label": "Televiisorid", "url": CATEGORY_URLS["tvs"]},
        {"value": "phones", "label": "Nutitelefonid", "url": CATEGORY_URLS["phones"]},
    ]


def resolve_category_url(category):
    if category not in CATEGORY_URLS:
        raise ValueError(f"Unknown category: {category}")
    return CATEGORY_URLS[category]


def run_scraper(
    category=DEFAULT_CATEGORY,
    min_pages=DEFAULT_MIN_PAGES,
    min_products=DEFAULT_MIN_PRODUCTS,
    keyword=DEFAULT_KEYWORD,
):
    start_url = resolve_category_url(category)
    SEEN_PRODUCT_LINKS.clear()
    items = scrape_page(
        start_url,
        1,
        [],
        min_pages=min_pages,
        min_products=min_products,
        keyword=keyword,
    )
    save_results(items)
    save_to_db(items)
    return items


if __name__ == "__main__":
    run_scraper()
