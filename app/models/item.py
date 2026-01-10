from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Item:
    title: str
    link: str
    published_at: datetime
    author: str
    source: str

    def to_row(self) -> dict[str, str]:
        return {
            "title": self.title,
            "link": self.link,
            "published_at": self.published_at.isoformat(timespec="seconds"),
            "author": self.author,
            "source": self.source,
        }
