#!/usr/bin/env python3
"""
main.py — Command-line entry point for the book scraper.

Examples:
    python main.py                          # scrape everything to books.csv
    python main.py --pages 3 --format json  # first 3 pages, as JSON
    python main.py --out data/books.csv     # custom output path
"""

import argparse
import logging
import sys

from scraper.exporter import to_csv, to_json
from scraper.pipeline import scrape_catalogue


def setup_logging(verbose):
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s  %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )


def main():
    ap = argparse.ArgumentParser(description="Scrape book data from books.toscrape.com")
    ap.add_argument("--pages", type=int, default=None,
                    help="Max number of pages to scrape (default: all)")
    ap.add_argument("--format", choices=["csv", "json"], default="csv",
                    help="Output format (default: csv)")
    ap.add_argument("--out", default=None,
                    help="Output file path (default: books.csv / books.json)")
    ap.add_argument("-v", "--verbose", action="store_true", help="Verbose logging")
    args = ap.parse_args()

    setup_logging(args.verbose)

    try:
        books = scrape_catalogue(max_pages=args.pages)
    except KeyboardInterrupt:
        sys.exit("\nInterrupted by user.")

    if not books:
        sys.exit("No data scraped. Check your connection or the target site.")

    out = args.out or f"books.{args.format}"
    if args.format == "csv":
        to_csv(books, out)
    else:
        to_json(books, out)

    # Quick stats so the run ends with something readable.
    priced = [b["price"] for b in books if b["price"] is not None]
    avg = sum(priced) / len(priced) if priced else 0
    in_stock = sum(1 for b in books if b["in_stock"])
    print(f"\nDone. {len(books)} books scraped.")
    print(f"  In stock     : {in_stock}/{len(books)}")
    print(f"  Avg price    : £{avg:.2f}")
    print(f"  Saved to     : {out}\n")


if __name__ == "__main__":
    main()
