import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class FeedEntry(dict):
    """Entry, совместимый с вашим парсером: есть .get и есть published_parsed как атрибут."""
    def __init__(self, *args, published_parsed=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.published_parsed = published_parsed


@pytest.fixture
def mock_feed():
    entry = FeedEntry(
        {"title": "Test title", "link": "https://example.com/1", "author": "Test Author"},
        published_parsed=(2026, 1, 8, 10, 0, 0),
    )
    return SimpleNamespace(entries=[entry])
