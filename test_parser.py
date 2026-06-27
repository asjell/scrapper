"""
test_parser.py — Unit tests for the pure parsing functions.

These run offline against a saved HTML fixture, so they're fast and
deterministic — no network, no flakiness. Run with: pytest
"""

from pathlib import Path

import pytest

from scraper.parser import (
    find_next_page,
    parse_listing_page,
    parse_price,
    parse_rating,
)

FIXTURE = Path(__file__).parent / "fixtures" / "listing_page.html"


@pytest.fixture
def html():
    return FIXTURE.read_text(encoding="utf-8")


# ---- parse_price ----
@pytest.mark.parametrize("raw,expected", [
    ("£51.77", 51.77),
    ("£0.00", 0.0),
    ("$12.50", 12.50),
    ("1,234.56", 1234.56),
    ("", None),
    ("not a price", None),
    (None, None),
])
def test_parse_price(raw, expected):
    assert parse_price(raw) == expected


# ---- parse_rating ----
@pytest.mark.parametrize("classes,expected", [
    (["star-rating", "Three"], 3),
    (["star-rating", "Five"], 5),
    (["star-rating", "One"], 1),
    (["star-rating"], None),          # missing rating word
    (["star-rating", "Bogus"], None), # unknown word
])
def test_parse_rating(classes, expected):
    assert parse_rating(classes) == expected


# ---- parse_listing_page ----
def test_listing_returns_all_books(html):
    books = parse_listing_page(html)
    assert len(books) == 3


def test_first_book_fields(html):
    book = parse_listing_page(html)[0]
    assert book["title"] == "A Light in the Attic"
    assert book["price"] == 51.77
    assert book["rating"] == 3
    assert book["in_stock"] is True
    assert book["url"].endswith("a-light-in-the-attic_1000/index.html")


def test_ratings_parsed_across_books(html):
    ratings = [b["rating"] for b in parse_listing_page(html)]
    assert ratings == [3, 1, 5]


def test_all_books_have_required_fields(html):
    for book in parse_listing_page(html):
        for field in ("title", "price", "rating", "in_stock", "url"):
            assert field in book


# ---- find_next_page ----
def test_finds_next_page(html):
    nxt = find_next_page(html, "https://books.toscrape.com/catalogue/page-1.html")
    assert nxt.endswith("page-2.html")


def test_no_next_page_when_absent():
    html_no_next = "<html><body><ul class='pager'></ul></body></html>"
    assert find_next_page(html_no_next) is None
