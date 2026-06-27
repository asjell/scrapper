"""
config.py — Central configuration.

Keeping settings in one place (not scattered through the code) means the
behaviour can be tuned without touching logic — a deliberate design choice.
"""

# Target site — a public sandbox built specifically for scraping practice.
BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = "https://books.toscrape.com/catalogue/page-1.html"

# Politeness: how long to wait between requests (seconds).
# Never hammer a server — this is both courtesy and good practice.
REQUEST_DELAY = 1.0

# Network resilience.
TIMEOUT = 10          # seconds before a request gives up
MAX_RETRIES = 3       # how many times to retry a failed request
RETRY_BACKOFF = 2.0   # seconds added per retry attempt

# Identify the scraper honestly rather than spoofing a browser.
USER_AGENT = "BookScraper/1.0 (portfolio project; contact: hello@asjal.dev)"

# Rating words on the site map to numbers.
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
