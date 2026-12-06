"""Layout engines: turn classified icons into positions per monitor.

Modes:
  grid    - plain N-column grid, top-left origin, per monitor
  groups  - category zones side by side, each zone a mini grid
  column  - dense narrow column pinned to the right edge (dock style)

Positions are physical pixels; item x,y is the icon's top-left cell corner.
"""
from __future__ import annotations

import ctypes
import json
from pathlib import Path
from ctypes import byref, wintypes

user32 = ctypes.windll.user32

ORDER = ["game", "program", "web", "document", "media", "archive", "folder",
         "personal", "other"]
LABEL_KO = {
    "game": "게임", "program": "프로그램", "web": "웹", "document": "문서",
    "media": "이미지/미디어", "archive": "압축", "folder": "폴더",
    "personal": "개인", "system": "시스템", "other": "기타",
}


def monitors() -> list[tuple[int, int, int, int]]:
    """(left, top, right, bottom) work areas, primary first."""
    out: list[tuple] = []

    class MONITORINFOEXW(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                    ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD),
                    ("szDevice", wintypes.WCHAR * 32)]

    # EnumDisplayMonitors gives rcWork via MONITORINFOEXW (work area, no taskbar)
    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p,
                        ctypes.POINTER(wintypes.RECT), ctypes.c_void_p)
    def _cb_work(monitor, _hdc, rect, _data):
        mi = MONITORINFOEXW()
        mi.cbSize = ctypes.sizeof(mi)
        user32.GetMonitorInfoW(monitor, byref(mi))
        w = mi.rcWork
        out.append((w.left, w.top, w.right, w.bottom))
        return True

    user32.EnumDisplayMonitors(None, None, _cb_work, None)
    out.sort(key=lambda r: (r[0] > 0, r[0]))  # primary (negative/leftmost origin logic kept simple)
    return out


def monitor_of(x: int, y: int, mons: list[tuple]) -> int:
    for i, (l, t, r, b) in enumerate(mons):
        if l <= x < r and t <= y < b:
            return i
    return 0


def assign_monitors(items: list[dict], mons: list[tuple]) -> dict[int, list[dict]]:
    per: dict[int, list[dict]] = {i: [] for i in range(len(mons))}
    for it in items:
        cx = it["x"] + 40
        cy = it["y"] + 40
        per[monitor_of(cx, cy, mons)].append(it)
    return per


def layout_grid(items: list[dict], work: tuple, cols: int, cell: tuple,
                margin: int = 14) -> None:
    l, t, r, b = work
    x0, y0 = l + margin, t + margin
    cols = max(1, cols)
    rows = max(1, (b - t - 2 * margin) // cell[1])
    for n, it in enumerate(items):
        # fill columns first so category runs read vertically? no — row-major
        i = n
        c, rw = i % cols, i // cols
        it["tx"], it["ty"] = x0 + c * cell[0], y0 + rw * cell[1]
    _ = rows


def layout_groups(items: list[dict], work: tuple, cell: tuple,
                  zone_gap: int = 26, margin: int = 14) -> None:
    """Each category gets a vertical zone; zones flow left->right, wrapping
    rows whose height is the tallest zone placed in it."""
    l, t, r, b = work
    zones: dict[str, list[dict]] = {}
    for it in items:
        zones.setdefault(it["cat"], []).append(it)
    x, y = l + margin, t + margin
    row_h = 0

    def fit(n: int, avail_h: int) -> tuple[int, int]:
        cols = max(1, min(n, max(2, int(n ** 0.5 * 1.6))))
        rows = -(-n // cols)
        max_rows = max(1, avail_h // cell[1])
        if rows > max_rows:
            cols = -(-n // max_rows)
            rows = -(-n // cols)
        return cols, min(rows, max_rows)

    for cat in ORDER + [c for c in zones if c not in ORDER]:
        group = zones.get(cat)
        if not group:
            continue
        cols, _ = fit(len(group), b - margin - y)
        zw = cols * cell[0]
        if x + zw > r - margin and x > l + margin:
            x = l + margin
            y += row_h * cell[1] + zone_gap
            row_h = 0
            cols, _ = fit(len(group), b - margin - y)
            zw = cols * cell[0]
        cols, _ = fit(len(group), b - margin - y)
        for n, it in enumerate(group):
            c, rw = n % cols, n // cols
            it["tx"], it["ty"] = x + c * cell[0], y + rw * cell[1]
        row_h = max(row_h, -(-len(group) // cols))
        x += zw + zone_gap


def layout_columns(items: list[dict], work: tuple, cell: tuple, n_cols: int = 3,
                   margin: int = 14) -> None:
    """Dock style: pinned to the RIGHT edge, top-down per column."""
    l, t, r, b = work
    rows = max(1, (b - t - 2 * margin) // cell[1])
    for n, it in enumerate(items):
        c = n // rows          # fill rightmost column first
        rw = n % rows
        x = r - margin - cell[0] * (c + 1)
        it["tx"], it["ty"] = x, t + margin + rw * cell[1]


def snapshot(items: list[dict], path: Path | str) -> None:
    data = [{"name": it["name"], "x": it["x"], "y": it["y"]} for it in items]
    Path(path).write_text(json.dumps(data, ensure_ascii=False), "utf-8")


def restore(path: Path | str, items_by_name: dict[str, list[dict]]) -> list[tuple[int, int, int]]:
    """Return (listview_index, x, y) to restore; matches by name order."""
    data = json.loads(Path(path).read_text("utf-8"))
    out = []
    seen: dict[str, int] = {}
    for rec in data:
        k = rec["name"]
        idx = seen.get(k, 0)
        seen[k] = idx + 1
        lst = items_by_name.get(k)
        if lst and idx < len(lst):
            out.append((lst[idx]["index"], rec["x"], rec["y"]))
    return out
