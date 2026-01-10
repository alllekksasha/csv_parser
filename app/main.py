import tkinter as tk

from .core.logger import setup_logger
from .ui.window import RSSWindow


def main() -> None:
    setup_logger()
    root = tk.Tk()
    RSSWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
