"""
exporter.py — Write scraped data to disk.

Output format is a concern of its own, kept separate from how the data was
gathered. Adding a new format later (e.g. Excel) means adding one function here.
"""

import csv
import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)

FIELDNAMES = ["title", "price", "rating", "in_stock", "availability", "url"]


def to_csv(records, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(records)
    log.info("Wrote %d rows to %s", len(records), path)


def to_json(records, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    log.info("Wrote %d records to %s", len(records), path)
