from unittest.mock import patch

from app.parsers.rss import parse_rss


def test_parse_rss(mock_feed):
    with patch("app.parsers.rss.feedparser.parse", return_value=mock_feed):
        items = parse_rss("https://test/rss", "test")

    assert len(items) == 1
    assert items[0].title == "Test title"
    assert items[0].link == "https://example.com/1"
    assert items[0].author == "Test Author"
    assert items[0].source == "test"
