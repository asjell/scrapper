"""
parser.py — Pure HTML parsing. No network, no side effects.

Every function here takes HTML (or a parsed element) and returns data.
Because nothing here touches the network, all of it can be unit-tested
against saved HTML fixtures — fast, deterministic, and offline.
"""

from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .config import BASE_URL, RATING_MAP


def parse_price(raw):
    """'£51.77' -> 51.77. Returns None if it can't be read."""
    if not raw:
        return None
    cleaned = raw.strip().lstrip("£$").replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_rating(class_list):
    """The rating is encoded as a CSS class, e.g. 'star-rating Three'."""
    for word, number in RATING_MAP.items():
        if word in class_list:
            return number
    return None


def parse_book(article, page_url=BASE_URL):
    """Extract one book's data from a <article class="product_pod"> element."""
    title_tag = article.select_one("h3 a")
    title = title_tag.get("title", "").strip() if title_tag else None

    rel_link = title_tag.get("href", "") if title_tag else ""
    detail_url = urljoin(page_url, rel_link)

    price_tag = article.select_one("p.price_color")
    price = parse_price(price_tag.text if price_tag else "")

    avail_tag = article.select_one("p.instock.availability")
    availability = avail_tag.text.strip() if avail_tag else "Unknown"
    in_stock = "in stock" in availability.lower()

    rating_tag = article.select_one("p.star-rating")
    rating = parse_rating(rating_tag.get("class", [])) if rating_tag else None

    return {
        "title": title,
        "price": price,
        "rating": rating,
        "in_stock": in_stock,
        "availability": availability,
        "url": detail_url,
    }


def parse_listing_page(html, page_url=BASE_URL):
    """Return a list of book dicts from a catalogue page's HTML."""
    soup = BeautifulSoup(html, "lxml")
    articles = soup.select("article.product_pod")
    return [parse_book(a, page_url) for a in articles]


def find_next_page(html, page_url=BASE_URL):
    """Return the absolute URL of the next page, or None if this is the last."""
    soup = BeautifulSoup(html, "lxml")
    next_link = soup.select_one("li.next a")
    if not next_link:
        return None
    return urljoin(page_url, next_link.get("href", ""))
