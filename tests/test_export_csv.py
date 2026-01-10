import os
from datetime import datetime

from app.models.item import Item
from app.services.exporter import export_to_csv


def test_export_to_csv_creates_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    items = [
        Item(
            title="T",
            link="https://x",
            published_at=datetime(2026, 1, 8, 10, 0, 0),
            author="A",
            source="src",
        )
    ]

    path = export_to_csv(items)
    assert os.path.exists(path)

    with open(path, "r", encoding="utf-8-sig") as f:
        header = f.readline().strip()

    # У вас delimiter=";" для Excel, поэтому заголовок тоже с ';'
    assert header == "title;link;published_at;author;source"
