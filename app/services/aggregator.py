from __future__ import annotations

import logging
from typing import Dict,  List, Tuple

from ..models.item import Item
from ..parsers.rss import parse_rss
from ..storage.state import load_seen_links, save_seen_links

logger = logging.getLogger(__name__)


def aggregate(sources: Dict[str, str]) -> Tuple[List[Item], dict[str, int]]:
    downloaded = 0
    errors = 0

    all_items: list[Item] = []
    for source_name, url in sources.items():
        try:
            part = parse_rss(url, source_name)
            downloaded += len(part)
            all_items.extend(part)
        except Exception as e:
            errors += 1
            logger.error("Source failed %s: %s", source_name, e)

    unique_by_link: dict[str, Item] = {}
    for it in all_items:
        unique_by_link[it.link] = it
    in_run_unique = list(unique_by_link.values())

    seen = load_seen_links()
    new_items = [it for it in in_run_unique if it.link not in seen]
    save_seen_links(seen.union({it.link for it in new_items}))

    stats = {
        "downloaded": downloaded,
        "saved": len(new_items),
        "duplicates": downloaded - len(new_items),
        "errors": errors,
    }
    return new_items, stats

