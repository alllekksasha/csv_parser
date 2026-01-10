from __future__ import annotations

import json
import logging
import os
from typing import Set

logger = logging.getLogger(__name__)

STATE_DIR = "data"
STATE_FILE = os.path.join(STATE_DIR, "seen_links.json")


def load_seen_links() -> Set[str]:
    if not os.path.exists(STATE_FILE):
        return set()

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            payload = json.load(f)
        links = payload.get("links", [])
        return set(map(str, links))
    except Exception as e:
        logger.warning("Failed to read state file: %s", e)
        return set()


def save_seen_links(links: Set[str]) -> None:
    os.makedirs(STATE_DIR, exist_ok=True)
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"links": sorted(links)}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error("Failed to write state file: %s", e)
