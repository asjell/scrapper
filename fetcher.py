"""
fetcher.py — The only module that touches the network.

Isolating all HTTP here means the rest of the code stays pure and testable,
and any change to how we make requests (retries, headers, proxies) happens
in exactly one place.
"""

import logging
import time
import urllib.robotparser
from urllib.parse import urlparse

import requests

from .config import (
    MAX_RETRIES,
    REQUEST_DELAY,
    RETRY_BACKOFF,
    TIMEOUT,
    USER_AGENT,
)

log = logging.getLogger(__name__)


class Fetcher:
    """A polite HTTP client: one session, retries, delays, robots.txt checks."""

    def __init__(self, delay=REQUEST_DELAY):
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self._robots_cache = {}

    def _can_fetch(self, url):
        """Check the site's robots.txt before requesting a URL."""
        parsed = urlparse(url)
        root = f"{parsed.scheme}://{parsed.netloc}"
        if root not in self._robots_cache:
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(f"{root}/robots.txt")
            try:
                rp.read()
            except Exception:
                # If robots.txt can't be read, default to allowed but log it.
                log.warning("Could not read robots.txt for %s", root)
                rp = None
            self._robots_cache[root] = rp
        rp = self._robots_cache[root]
        return rp.can_fetch(USER_AGENT, url) if rp else True

    def get(self, url):
        """
        Fetch a URL with retries and a courtesy delay.
        Returns the response text, or None if every attempt fails.
        """
        if not self._can_fetch(url):
            log.warning("Blocked by robots.txt, skipping: %s", url)
            return None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = self.session.get(url, timeout=TIMEOUT)
                resp.raise_for_status()
                time.sleep(self.delay)  # be polite between successful hits
                return resp.text
            except requests.RequestException as e:
                wait = RETRY_BACKOFF * attempt
                log.warning(
                    "Attempt %d/%d failed for %s (%s). Retrying in %.1fs",
                    attempt, MAX_RETRIES, url, e, wait,
                )
                time.sleep(wait)

        log.error("Giving up on %s after %d attempts", url, MAX_RETRIES)
        return None
