# Software Development Life Cycle

This document walks through how this scraper was built, phase by phase. The
point isn't ceremony — it's to show that the tool was *designed*, not just
typed out, and that each decision has a reason behind it.

---

## 1. Requirements & Planning

**Goal:** Extract structured product data (title, price, rating, stock status,
link) from a paginated catalogue and save it in a format a non-technical person
can open — CSV or JSON.

**Functional requirements**
- Crawl every catalogue page by following "next" links.
- Extract five fields per product, reliably.
- Allow a page limit (for quick test runs) and a choice of output format.

**Non-functional requirements**
- *Polite*: respect `robots.txt`, identify the scraper honestly, rate-limit requests.
- *Resilient*: survive transient network errors via retries.
- *Maintainable*: if the site's HTML changes, the fix should live in one place.

**Target choice:** `books.toscrape.com` — a sandbox built specifically for
scraping practice. Using a sanctioned target keeps the project ethical and legal.

---

## 2. Design

The single most important decision: **separate the code by responsibility**, so
the part that touches the network is isolated from the part that interprets HTML.

```
            ┌──────────────┐
  main.py ──►   pipeline    │  orchestrates the crawl
            └──────┬───────┘
                   │ uses
        ┌──────────┴──────────┐
        ▼                     ▼
   ┌─────────┐          ┌──────────┐
   │ fetcher │          │  parser  │
   │ (network)│         │ (pure)   │
   └─────────┘          └──────────┘
        │                     │
        └─────► data ◄────────┘
                   │
                   ▼
              ┌──────────┐
              │ exporter │  CSV / JSON
              └──────────┘
```

| Module        | Responsibility                          | Touches network? |
|---------------|------------------------------------------|:----------------:|
| `config.py`   | All tunable settings in one place        | No |
| `parser.py`   | HTML → data. Pure functions.             | No |
| `fetcher.py`  | HTTP requests, retries, robots, delays   | **Yes** |
| `exporter.py` | Write records to CSV / JSON              | No |
| `pipeline.py` | Coordinate fetch → parse → next page     | No (delegates) |
| `main.py`     | CLI, logging, summary                    | No (delegates) |

**Why this matters:** because `parser.py` is pure, it can be fully tested
offline against a saved HTML file. The network — the slow, flaky part — is
sealed inside one module that can be swapped or mocked.

---

## 3. Implementation

Highlights of how the design shows up in the code:

- **Politeness is built in, not bolted on.** `fetcher.py` checks `robots.txt`,
  sends an honest `User-Agent`, and sleeps between requests.
- **Failures are expected.** Each request retries with increasing back-off
  before giving up, and the crawl stops cleanly rather than crashing.
- **Configuration is centralised.** Delays, timeouts, and URLs live in
  `config.py`, so behaviour can be tuned without reading the logic.

---

## 4. Testing

`tests/test_parser.py` runs **18 unit tests** against a saved HTML fixture
(`tests/fixtures/listing_page.html`) — no network needed.

Coverage includes the awkward cases that break naive scrapers:
- prices with currency symbols, commas, or junk text
- missing or unknown rating values
- the last page (no "next" link)

```bash
pytest -v        # all 18 pass in well under a second
```

Testing against a fixture is deliberate: tests stay fast and never fail just
because the site is down or slow.

---

## 5. Deployment

```bash
pip install -r requirements.txt
python main.py --pages 3 --format json
```

No database, no services — a single command produces a file. Easy to schedule
with `cron` or hand to a client to run themselves.

---

## 6. Maintenance

The site's markup will change eventually — that's the nature of scraping. When
it does:

- CSS selectors live only in `parser.py`, so updates are localised.
- The fixture can be refreshed and the tests re-run to confirm the fix.
- Logging surfaces exactly which page or field failed.

This is the real payoff of the layered design: **a change to the website
touches one file, and the tests tell you immediately whether the fix worked.**
