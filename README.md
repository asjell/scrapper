# Book Scraper

A clean, well-structured web scraper that extracts product data from a
paginated catalogue and exports it to **CSV or JSON**. Built as a portfolio
piece to demonstrate how I approach scraping work: ethically, resiliently, and
with a design that's easy to maintain.

Target site: [`books.toscrape.com`](https://books.toscrape.com) — a public
sandbox built specifically for scraping practice.

## What it extracts

For every book across all catalogue pages:

| Field          | Example                                   |
|----------------|-------------------------------------------|
| `title`        | A Light in the Attic                      |
| `price`        | 51.77                                     |
| `rating`       | 3                                         |
| `in_stock`     | true                                      |
| `availability` | In stock                                  |
| `url`          | https://books.toscrape.com/catalogue/...  |

## Quick start

```bash
pip install -r requirements.txt

python main.py                          # scrape all pages → books.csv
python main.py --pages 3 --format json  # first 3 pages → books.json
python main.py --out data/books.csv -v  # custom path, verbose logging
```

Sample output is included in [`data/`](data/) so you can see the shape of the
data without running anything.

## How it's built

The code is split by responsibility so it's easy to test and maintain:

```
scraper/
├── config.py      # all settings in one place
├── parser.py      # HTML → data  (pure, no network — fully unit-tested)
├── fetcher.py     # HTTP, retries, robots.txt, rate limiting
├── exporter.py    # write CSV / JSON
└── pipeline.py    # orchestrates the page-by-page crawl
main.py            # command-line interface
tests/             # 18 unit tests, run offline against a fixture
docs/SDLC.md       # full design & lifecycle write-up
```

The full design rationale — why it's structured this way and how each phase was
approached — is in **[docs/SDLC.md](docs/SDLC.md)**.

## Built responsibly

This scraper is deliberately polite:

- **Respects `robots.txt`** before requesting any URL.
- **Rate-limits** itself with a delay between requests.
- **Identifies honestly** via a descriptive `User-Agent` (no browser spoofing).
- **Retries gracefully** on transient network errors instead of crashing.

## Testing

```bash
pytest -v
```

All 18 tests run offline against a saved HTML fixture — fast and deterministic,
with no dependency on the live site being up.

## Requirements

Python 3.8+ and the packages in `requirements.txt` (`requests`,
`beautifulsoup4`, `lxml`, `pytest`).

---

Built by **Asjal** — Python & Web Developer.
