from datetime import datetime

from app.models.item import Item


def test_in_run_dedup_by_link():
    a = Item("A", "https://x", datetime.now(), "auth1", "s1")
    b = Item("B", "https://x", datetime.now(), "auth2", "s2")

    unique = {it.link: it for it in [a, b]}
    assert len(unique) == 1
