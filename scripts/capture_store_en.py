"""Capture the en-US Microsoft Store screenshot set (5 shots) from the real IconNest app.

T3031. Runs the real app (iconnest.app.App) with lang=en, borderless 1920x1080,
waits for the normal desktop scan to finish, then grabs:

  shots/store_en_01_desktop.png    real desktop as arranged by IconNest (app hidden)
  shots/store_en_02_window.png     main window, English UI
  shots/store_en_03_assign.png     per-category screen assignment dialog (English)
  shots/store_en_04_language.png   language picker open at the top of the list
  shots/store_en_05_languages.png  same picker scrolled to the non-Latin scripts

No app code is modified, desktop icons are not moved, no existing shot is overwritten.
"""
import ctypes
import sys
import time
import tkinter as tk
from ctypes import c_void_p
from pathlib import Path
from tkinter import ttk

ROOT = Path(r"C:\Users\sovit\projects\iconnest")
sys.path.insert(0, str(ROOT))

LOG_PATH = ROOT / "scripts" / "capture_store_en.log"
_log = open(LOG_PATH, "w", encoding="utf-8")


class _Tee:
    def __init__(self, *streams):
        self.streams = [s for s in streams if s is not None]

    def write(self, s):
        for st_ in self.streams:
            try:
                st_.write(s)
                st_.flush()
            except Exception:
                pass

    def flush(self):
        for st_ in self.streams:
            try:
                st_.flush()
            except Exception:
                pass


sys.stdout = _Tee(sys.stdout, _log)
sys.stderr = _Tee(sys.stderr, _log)

# keep the cmd.exe console out of the desktop capture
try:
    _hwnd = ctypes.windll.kernel32.GetConsoleWindow()
    if _hwnd:
        ctypes.windll.user32.ShowWindow(_hwnd, 0)
except Exception:
    pass

from PIL import Image, ImageGrab  # noqa: E402

try:
    ctypes.windll.user32.SetProcessDpiAwarenessContext(c_void_p(-4))
except Exception as e:  # pragma: no cover
    print("dpi flag failed", e)

from iconnest.app import App  # noqa: E402
from iconnest import i18n  # noqa: E402

SHOTS = ROOT / "shots"
OUT = {
    "desktop": SHOTS / "store_en_01_desktop.png",
    "window": SHOTS / "store_en_02_window.png",
    "assign": SHOTS / "store_en_03_assign.png",
    "language": SHOTS / "store_en_04_language.png",
    "languages": SHOTS / "store_en_05_languages.png",
}
SW, SH = 1920, 1080

root = tk.Tk()
app = App(root, lang_override="en")
print("lang", i18n.LANG, "title", root.title())

root.overrideredirect(True)
root.geometry(f"{SW}x{SH}+0+0")
root.attributes("-topmost", True)

st = {"combo": None, "t": 0, "dialog": None}


def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)


def find_lang_combo():
    for w in walk(root):
        if isinstance(w, ttk.Combobox) and "English" in list(w.cget("values") or []):
            return w
    return None


def grab(path):
    root.update()
    ImageGrab.grab(bbox=(0, 0, SW, SH)).save(path)
    im = Image.open(path)
    print("saved", path.name, im.size, path.stat().st_size, "bytes")


def ui_strings():
    """Dump visible English strings (proves the UI chrome is English)."""
    texts = []
    for w in walk(root):
        try:
            if isinstance(w, (tk.Button, ttk.Button, tk.Label, tk.Radiobutton, tk.Checkbutton)):
                tx = w.cget("text")
                if tx:
                    texts.append(str(tx))
        except Exception:
            pass
    return texts


def finish():
    for p in OUT.values():
        if not p.exists():
            print("MISSING", p)
    root.destroy()


def wait_ready():
    st["t"] += 1
    n = len(getattr(app, "items", []) or [])
    busy = bool(getattr(app, "busy", False))
    if (n == 0 or busy) and st["t"] < 120:
        root.after(500, wait_ready)
        return
    print("ready items", n, "busy", busy, "waited_s", st["t"] * 0.5)
    print("ui strings:", " | ".join(ui_strings()))
    try:
        print("tree headings:", [app.tree.heading(c).get("text") for c in ("cat", "src", "name", "target")])
    except Exception as e:
        print("tree heading probe failed", e)
    root.after(1000, shoot_desktop)


def shoot_desktop():
    # hide the app so the real desktop (already arranged by IconNest) is what is captured
    root.withdraw()
    root.update()
    root.after(1200, grab_desktop)


def grab_desktop():
    grab(OUT["desktop"])
    root.deiconify()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.geometry(f"{SW}x{SH}+0+0")
    root.lift()
    root.update()
    root.after(1200, shoot_window)


def shoot_window():
    grab(OUT["window"])
    root.after(300, open_lang)


def open_lang():
    combo = find_lang_combo()
    print("combo", combo, "value", combo.get() if combo else None,
          "choices", len(combo.cget("values") or []) if combo else 0)
    if not combo:
        finish()
        return
    st["combo"] = combo
    combo.focus_set()
    combo.event_generate("<Button-1>", x=combo.winfo_width() - 8, y=combo.winfo_height() // 2)
    root.after(900, shoot_lang_top)


def popdown_listbox(combo):
    try:
        pd = root.tk.call("ttk::combobox::PopdownWindow", combo)
        return f"{pd}.f.l"
    except Exception as e:
        print("popdown probe failed", e)
        return None


def shoot_lang_top():
    grab(OUT["language"])
    root.after(300, shoot_lang_bottom)


def shoot_lang_bottom():
    lb = popdown_listbox(st["combo"])
    if lb:
        try:
            root.tk.call(lb, "yview", "moveto", 1.0)
            root.update()
            root.after(400, grab_lang_bottom)
            return
        except Exception as e:
            print("scroll failed", e)
    grab_lang_bottom()


def grab_lang_bottom():
    grab(OUT["languages"])
    try:
        st["combo"].event_generate("<Escape>")
    except Exception:
        pass
    root.after(400, open_assign)


def open_assign():
    app._assign_dialog()
    root.update()
    dlg = None
    for w in root.winfo_children():
        if isinstance(w, tk.Toplevel):
            dlg = w
    if dlg is None:
        print("assign dialog not found")
        root.after(200, finish)
        return
    st["dialog"] = dlg
    dlg.attributes("-topmost", True)
    dlg.update_idletasks()
    dw, dh = dlg.winfo_width(), dlg.winfo_height()
    dlg.geometry(f"+{(SW - dw) // 2}+{(SH - dh) // 2}")
    dlg.lift()
    root.after(900, shoot_assign)


def shoot_assign():
    root.update()
    grab(OUT["assign"])
    try:
        st["dialog"].destroy()
    except Exception:
        pass
    root.after(300, finish)


root.after(1500, wait_ready)
root.mainloop()
print("DONE")
