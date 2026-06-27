"""
pipeline.py — Orchestration. Ties fetcher + parser together to crawl pages.

This is the 'conductor': it knows the order of operations (fetch a page,
parse it, find the next one, repeat) but delegates the actual work to the
specialised modules.
"""

import logging

from .config import CATALOGUE_URL
from .fetcher import Fetcher
from .parser import find_next_page, parse_listing_page

log = logging.getLogger(__name__)


def scrape_catalogue(start_url=CATALOGUE_URL, max_pages=None):
    """
    Crawl the catalogue page by page following 'next' links.

    Args:
        start_url:  where to begin.
        max_pages:  optional cap on pages (None = until there are no more).

    Returns:
        A flat list of book records.
    """
    fetcher = Fetcher()
    all_books = []
    url = start_url
    page_num = 0

    while url:
        page_num += 1
        log.info("Fetching page %d: %s", page_num, url)

        html = fetcher.get(url)
        if html is None:
            log.error("Page %d failed; stopping crawl.", page_num)
            break

        books = parse_listing_page(html, url)
        all_books.extend(books)
        log.info("Page %d: found %d books (running total %d)",
                 page_num, len(books), len(all_books))

        if max_pages and page_num >= max_pages:
            log.info("Reached page limit (%d). Stopping.", max_pages)
            break

        url = find_next_page(html, url)

    log.info("Crawl complete: %d books across %d page(s).", len(all_books), page_num)
    return all_books
