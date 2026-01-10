import csv
import logging
import os
from datetime import datetime
from typing import List

from ..models.item import Item

logger = logging.getLogger(__name__)


def export_to_csv(items: List[Item]) -> str:
    os.makedirs("output", exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path = f"output/news_{ts}.csv"

    fieldnames = ["title", "link", "published_at", "author", "source"]

    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        for it in items:
            writer.writerow(it.to_row())

    logger.info("CSV saved: %s (%d rows)", path, len(items))
    return path
