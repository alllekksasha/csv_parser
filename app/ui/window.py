from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import messagebox

from ..core.config import RSS_URL, SOURCE_NAME
from ..services.aggregator import aggregate
from ..services.exporter import export_to_csv


def rr(canvas: tk.Canvas, x1: int, y1: int, x2: int, y2: int, r: int, **kw):
    p = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2,
         x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
    return canvas.create_polygon(p, smooth=True, **kw)


class RBtn:
    def __init__(self, c: tk.Canvas, x: int, y: int, w: int, h: int, r: int,
                 text: str, bg: str, fg: str, cmd):
        self.cmd = cmd
        self.rect = rr(c, x, y, x+w, y+h, r, fill=bg, outline="")
        self.txt = c.create_text(
            x + w // 2,
            y + h // 2,
            text=text,
            fill=fg,
            font=("Segoe UI", 12, "bold"),
        )
        c.tag_bind(self.rect, "<Button-1>", lambda e: self.cmd())
        c.tag_bind(self.txt, "<Button-1>",  lambda e: self.cmd())


class RSSWindow:
    BG, CARD = "#1f2937", "#111827"
    ACCENT, TEXT, MUTED = "#22c55e", "#e5e7eb", "#9ca3af"
    SECONDARY = "#374151"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Lenta RSS → CSV")
        root.geometry("560x320")
        root.resizable(False, False)
        root.configure(bg=self.BG)
        self._ui()

    def _ui(self) -> None:
        c = self.canvas = tk.Canvas(
            self.root, 
            width=560, 
            height=320, 
            bg=self.BG, 
            highlightthickness=0
        )
        c.pack(fill="both", expand=True)

        rr(c, 30, 30, 530, 290, 20, fill=self.CARD, outline="")
        c.create_text(
            280, 
            70, 
            text="Экспорт новостей в CSV", 
            fill=self.TEXT, 
            font=("Segoe UI", 16, "bold")
        )
        c.create_text(
            280, 
            115,
            text="Источник: lenta.ru/rss/news\n" 
            "Нажмите кнопку, чтобы сохранить CSV в output/",
            fill=self.MUTED, 
            font=("Segoe UI", 10), 
            justify="center"
        )

        self.status = c.create_text(
            280, 
            155, 
            text="Готово к экспорту", 
            fill=self.MUTED, 
            font=("Segoe UI", 10)
        )

        y, h = 185, 46
        RBtn(c, 160, y, 200, h, 18, "СОХРАНИТЬ CSV", self.ACCENT, "white", self.export)
        RBtn(c, 365, y, 46,  h, 16, "🗑", self.SECONDARY, self.TEXT, self.clear_dedup)

    def _set_status(self, text: str) -> None:
        self.canvas.itemconfig(self.status, text=text)

    def export(self) -> None:
        self._set_status("Сбор новостей…")
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self) -> None:
        try:
            items, stats = aggregate({SOURCE_NAME: RSS_URL})
            path = export_to_csv(items)
            self.root.after(0, lambda: self._ok(path, stats))
        except Exception as exc:
            msg = str(exc)
            self.root.after(0, lambda m=msg: self._err(m))

    def _ok(self, path: str, stats: dict[str, int]) -> None:
        self._set_status("Экспорт завершён ✅")
        messagebox.showinfo(
            "Готово",
            f"CSV создан:\n{path}\n\n"
            f"Скачано: {stats['downloaded']}\n"
            f"Сохранено новых: {stats['saved']}\n"
            f"Дубликатов: {stats['duplicates']}\n"
            f"Ошибок: {stats['errors']}",
        )

    def _err(self, err: str) -> None:
        self._set_status("Ошибка ❌")
        messagebox.showerror("Ошибка", err)

    def clear_dedup(self) -> None:
        p = os.path.join("data", "seen_links.json")
        if not messagebox.askyesno("Очистить историю" ,
                                   "Удалить историю дедупликации?\n"
                                   "Следующий экспорт выгрузит новости заново."):
            return
        try:
            if os.path.exists(p):
                os.remove(p)
                self._set_status("История очищена 🧹")
                messagebox.showinfo("Готово", "История дедупликации очищена.")
            else:
                messagebox.showinfo("Инфо", "История уже пустая (файл не найден).")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
