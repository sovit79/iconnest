"""Capture the IconNest Store screenshot set (4 shots per language) from the real app.

T3060. Replaces the forced 1920x1080 borderless captures: the window is the real
IconNest window at its default 860x580 proportion, scaled x1.6 to 1376x928 so the
shot still clears the Microsoft Store 1366x768 minimum while keeping the true
window aspect (860/580 == 1376/928) and real OS window chrome (title bar).

Four different screens, per language (en, ko):
  01_window    main window after a real desktop scan, one category row selected
  02_menu      right-click category menu on a real row (real app code path)
  03_assign    per-category screen assignment dialog (centered over the window)
  04_language  language picker dropdown, opened for real

Usage (Windows, from the repo root):
    python scripts/capture_store_v2.py en
    python scripts/capture_store_v2.py ko

The user's own IconNest config is not read or written: cfg is redirected to a
temp file so the window always starts from defaults.
"""
from __future__ import annotations

import ctypes
import sys
import tempfile
import time
import tkinter as tk
from ctypes import c_void_p, wintypes
from pathlib import Path
from tkinter import ttk

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

LANG = (sys.argv[1] if len(sys.argv) > 1 else "en").strip() or "en"
PART = (sys.argv[2] if len(sys.argv) > 2 else "all").strip().lower() or "all"
LOG_PATH = ROOT / "scripts" / f"capture_store_v2_{LANG}.log"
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

try:  # keep the cmd.exe console out of the capture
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

import iconnest.app as A  # noqa: E402
from iconnest import i18n  # noqa: E402

A.CONFIG = Path(tempfile.gettempdir()) / f"iconnest_capture_cfg_{LANG}.json"
try:
    A.CONFIG.unlink()
except OSError:
    pass

SHOTS = ROOT / "shots"
PREFIX = f"store_{LANG}"
OUT = {
    "window": SHOTS / f"{PREFIX}_01_window.png",
    "menu": SHOTS / f"{PREFIX}_02_menu.png",
    "assign": SHOTS / f"{PREFIX}_03_assign.png",
    "language": SHOTS / f"{PREFIX}_04_language.png",
}
W, H = 1376, 928  # 860x580 x1.6 — same aspect, clears the 1366x768 Store minimum
u32 = ctypes.windll.user32

root = tk.Tk()
app = A.App(root, lang_override=LANG)
print("lang", i18n.LANG, "title", root.title())
root.geometry(f"{W}x{H}+0+0")
root.attributes("-topmost", True)
root.lift()
root.update()

st: dict = {"combo": None, "t": 0, "dialog": None, "menu": None}


def frame_rect():
    hwnd = u32.GetParent(root.winfo_id()) or root.winfo_id()
    r = wintypes.RECT()
    u32.GetWindowRect(hwnd, ctypes.byref(r))
    return (r.left, r.top, r.right, r.bottom)


def grab(path: Path, rect=None, pump=True):
    if pump:
        root.update()
    rect = rect or frame_rect()
    im = ImageGrab.grab(bbox=rect)
    im.save(path)
    print("saved", path.name, im.size, path.stat().st_size, "bytes", "rect", rect)


def walk(w):
    yield w
    for c in w.winfo_children():
        yield from walk(c)


def find_lang_combo():
    for w in walk(root):
        if isinstance(w, ttk.Combobox) and "English" in list(w.cget("values") or []):
            return w
    return None


def wait_ready():
    st["t"] += 1
    n = len(getattr(app, "items", []) or [])
    busy = bool(getattr(app, "busy", False))
    if (n == 0 or busy) and st["t"] < 120:
        root.after(500, wait_ready)
        return
    print("ready items", n, "busy", busy, "waited_s", st["t"] * 0.5)
    if PART == "b":
        root.after(700, shoot_assign)
    else:
        root.after(700, shoot_window)


def select_first_row():
    for iid in app.tree.get_children():
        it = app._row_item.get(iid) or {}
        if it.get("cat") not in (None, "system"):
            app.tree.selection_set(iid)
            app.tree.focus(iid)
            app.tree.see(iid)
            return iid
    return None


def shoot_window():
    iid = select_first_row()
    print("selected row", iid, (app._row_item.get(iid) or {}).get("cat"))
    root.update()
    root.after(400, lambda: (grab(OUT["window"]), root.after(300, shoot_menu)))


def shoot_menu():
    iid = None
    for cand in app.tree.get_children():
        it = app._row_item.get(cand) or {}
        if it.get("cat") not in (None, "system"):
            iid = cand
            break
    if iid is None:
        print("no row for menu")
        root.after(100, shoot_assign)
        return
    bb = app.tree.bbox(iid)
    print("menu row bbox", bb)
    if not bb:
        root.after(100, shoot_assign)
        return
    x = app.tree.winfo_rootx() + bb[0] + bb[2] // 2
    y = app.tree.winfo_rooty() + bb[1] + bb[3] // 2
    real_popup = tk.Menu.tk_popup

    def remember(self, px, py):  # tk_popup blocks in a modal menu loop; grab from a timer
        st["menu"] = self
        real_popup(self, px, py)
        print("tk_popup returned", flush=True)

    tk.Menu.tk_popup = remember
    root.after(500, grab_menu)
    try:
        app._on_row_right_click(type("E", (), {"y": bb[1] + bb[3] // 2,
                                               "x_root": x, "y_root": y})())
    finally:
        tk.Menu.tk_popup = real_popup
    root.after(400, shoot_assign)


def grab_menu():
    grab(OUT["menu"], pump=False)
    # tk_popup blocks in a Windows menu loop; an Escape keypress dismisses it
    # (menu.unpost() from a timer does not break the loop).
    try:
        u = ctypes.windll.user32
        u.keybd_event(0x1B, 0, 0, 0)
        time.sleep(0.05)
        u.keybd_event(0x1B, 0, 2, 0)
        time.sleep(0.2)
        if not st.get("returned"):
            u.SetCursorPos(1200, 900)
            u.mouse_event(0x0002, 0, 0, 0, 0)   # left down
            u.mouse_event(0x0004, 0, 0, 0, 0)   # left up
    except Exception as e:
        print("esc failed", e, flush=True)
    print("esc sent", flush=True)


def shoot_assign():
    print("shoot_assign enter", flush=True)
    app._assign_dialog()
    root.update()
    dlg = None
    for w in root.winfo_children():
        if isinstance(w, tk.Toplevel):
            dlg = w
    print("dialog", dlg, flush=True)
    if dlg is None:
        print("assign dialog not found")
        root.after(200, shoot_language)
        return
    st["dialog"] = dlg
    dlg.attributes("-topmost", True)
    dlg.update_idletasks()
    dw, dh = dlg.winfo_reqwidth(), dlg.winfo_reqheight()
    fx, fy, fr, fb = frame_rect()
    dlg.geometry(f"+{fx + (fr - fx - dw) // 2}+{fy + (fb - fy - dh) // 2}")
    dlg.lift()
    print("dialog placed", dw, dh, flush=True)
    root.after(700, grab_assign)


def grab_assign():
    print("grab_assign enter", flush=True)
    grab(OUT["assign"])
    try:
        st["dialog"].destroy()
    except Exception:
        pass
    root.after(300, shoot_language)


def shoot_language():
    print("shoot_language enter", flush=True)
    combo = find_lang_combo()
    print("combo", combo, "value", combo.get() if combo else None)
    if not combo:
        finish()
        return
    st["combo"] = combo
    combo.focus_set()
    combo.event_generate("<Button-1>", x=combo.winfo_width() - 8,
                         y=combo.winfo_height() // 2)
    root.after(900, grab_language)


def grab_language():
    grab(OUT["language"])
    try:
        st["combo"].event_generate("<Escape>")
    except Exception:
        pass
    root.after(400, finish)


def finish():
    for p in OUT.values():
        print("MISSING" if not p.exists() else "ok", p.name)
    root.destroy()


root.after(1500, wait_ready)
root.after(60000, lambda: (print("WATCHDOG timeout", flush=True), root.destroy()))
root.mainloop()
print("DONE", LANG)
