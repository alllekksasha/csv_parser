import logging
from datetime import datetime

import feedparser

from ..models.item import Item

MAX_ITEMS = 30

logger = logging.getLogger(__name__)


def _get_author(entry) -> str:
    # feedparser может хранить автора в разных местах
    # 1) entry.author
    val = getattr(entry, "author", None)
    if val:
        return str(val).strip()

    # 2) entry.get("author")
    try:
        val = entry.get("author")
        if val:
            return str(val).strip()
    except Exception:
        pass

    # 3) authors list
    authors = getattr(entry, "authors", None)
    if authors and isinstance(authors, list) and len(authors) > 0:
        name = authors[0].get("name") if isinstance(authors[0], dict) else None
        if name:
            return str(name).strip()

    return ""


def parse_rss(url: str, source_name: str) -> list[Item]:
    logger.info("Parsing RSS: %s (%s)", source_name, url)
    try:
        feed = feedparser.parse(url)
        items: list[Item] = []

        for entry in getattr(feed, "entries", [])[:MAX_ITEMS]:
            pub_parsed = getattr(entry, "published_parsed", None)
            pub_date = datetime(*pub_parsed[:6]) if pub_parsed else datetime.now()

            title = (entry.get("title") or "").strip() or "No title"
            link = (entry.get("link") or "").strip()
            author = _get_author(entry)

            items.append(
                Item(
                    title=title,
                    link=link,
                    published_at=pub_date,
                    author=author,
                    source=source_name,
                )
            )

        logger.info("Parsed %d items", len(items))
        return items
    except Exception as e:
        logger.exception("RSS parse error: %s", e)
        return []
