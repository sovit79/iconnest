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
user32.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
user32.GetMonitorInfoW.restype = wintypes.BOOL
user32.EnumDisplayMonitors.argtypes = [
    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
]
user32.EnumDisplayMonitors.restype = wintypes.BOOL

MONITORINFOF_PRIMARY = 0x00000001

ORDER = ["game", "program", "web", "document", "media", "archive", "folder",
         "personal", "other"]
# Category display labels moved to i18n.cat_label() (EN default + KO).


def _kind_key(it: dict) -> tuple:
    """Sort key that keeps same-kind icons adjacent: category order first,
    then the folder/app they belong to (target dir), then name."""
    try:
        rank = ORDER.index(it["cat"])
    except ValueError:
        rank = len(ORDER)
    tgt = str(it.get("target") or it.get("path") or "").lower()
    if tgt.startswith("steam://") or tgt.startswith("battlenet://"):
        fam = "launcher:" + tgt.split("://")[0]
    else:
        fam = str(Path(tgt).parent) if tgt else ""
    return (rank, fam, (it.get("name") or "").lower())


def sort_same_kind(items: list[dict]) -> list[dict]:
    return sorted(items, key=_kind_key)


def _sort_monitors(raw: list[tuple[bool, int, int, int, int]]) -> list[tuple[int, int, int, int]]:
    """Sort (is_primary, l, t, r, b) so primary monitor is always index 0."""
    raw.sort(key=lambda m: (not m[0], m[1], m[2]))
    return [(l, t, r, b) for _, l, t, r, b in raw]


def monitors() -> list[tuple[int, int, int, int]]:
    """(left, top, right, bottom) work areas, primary first."""
    out: list[tuple[bool, int, int, int, int]] = []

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
        if user32.GetMonitorInfoW(monitor, byref(mi)):
            w = mi.rcWork
            is_primary = bool(mi.dwFlags & MONITORINFOF_PRIMARY)
            out.append((is_primary, w.left, w.top, w.right, w.bottom))
        return True

    user32.EnumDisplayMonitors(None, None, ctypes.cast(_cb_work, ctypes.c_void_p), None)
    return _sort_monitors(out)


def monitor_of(x: int, y: int, mons: list[tuple]) -> int:
    for i, (l, t, r, b) in enumerate(mons):
        if l <= x < r and t <= y < b:
            return i
    return 0


def assign_monitors(items: list[dict], mons: list[tuple]) -> dict[int, list[dict]]:
    """Default split: every icon stays on the monitor it currently sits on."""
    per: dict[int, list[dict]] = {i: [] for i in range(len(mons))}
    for it in items:
        cx = it["x"] + 40
        cy = it["y"] + 40
        per[monitor_of(cx, cy, mons)].append(it)
    return per


def assign_monitors_forced(items: list[dict], mons: list[tuple], target: int,
                           cat_screen: dict[str, int] | None = None
                           ) -> dict[int, list[dict]]:
    """User-driven split.

    target: -1 = auto (keep per screen), else put everything on monitor
            `target`, except categories explicitly mapped in cat_screen
            ({cat: monitor_index}, -1/absent = auto per screen).
    """
    per: dict[int, list[dict]] = {i: [] for i in range(len(mons))}
    cs = cat_screen or {}
    for it in items:
        mi = cs.get(it["cat"], target)
        if mi is None or mi < 0 or mi >= len(mons):
            mi = monitor_of(it["x"] + 40, it["y"] + 40, mons)
        per[mi].append(it)
    return {i: g for i, g in per.items() if g}


def layout_grid(items: list[dict], work: tuple, cols: int, cell: tuple,
                margin: int = 14, cluster: bool = False) -> None:
    l, t, r, b = work
    x0, y0 = l + margin, t + margin
    max_cols = max(1, (r - l - 2 * margin) // cell[0])
    cols = max(1, min(cols, max_cols))
    rows = max(1, (b - t - 2 * margin) // cell[1])
    page_cap = cols * rows
    seq = sort_same_kind(items) if cluster else items
    for n, it in enumerate(seq):
        page, rem = divmod(n, page_cap)
        c, rw = rem % cols, rem // cols
        col_abs = page * cols + c
        # Keep inside horizontal monitor bounds if overflow exceeds screen width
        if col_abs >= max_cols:
            col_abs = n % max_cols
            rw = min(rows - 1, n // max_cols)
        it["tx"] = x0 + col_abs * cell[0]
        it["ty"] = y0 + rw * cell[1]


def layout_groups(items: list[dict], work: tuple, cell: tuple,
                  zone_gap: int = 26, margin: int = 14,
                  cluster: bool = True) -> None:
    """Each category gets a vertical zone; zones flow left->right, wrapping
    rows whose height is the tallest zone placed in it."""
    l, t, r, b = work
    max_w_cols = max(1, (r - l - 2 * margin) // cell[0])
    zones: dict[str, list[dict]] = {}
    for it in items:
        zones.setdefault(it["cat"], []).append(it)
    if cluster:
        for g in zones.values():
            g.sort(key=_kind_key)   # same publisher/app adjacent inside zone
    x, y = l + margin, t + margin
    row_h = 0

    def fit(n: int, avail_h: int) -> tuple[int, int]:
        cols = max(1, min(n, max(2, int(n ** 0.5 * 1.6))))
        rows = -(-n // cols)
        max_rows = max(1, avail_h // cell[1])
        if rows > max_rows:
            cols = -(-n // max_rows)
        cols = max(1, min(cols, max_w_cols))
        rows = -(-n // cols)
        return cols, rows

    for cat in ORDER + [c for c in zones if c not in ORDER]:
        group = zones.get(cat)
        if not group:
            continue
        cols, _ = fit(len(group), max(cell[1], b - margin - y))
        zw = cols * cell[0]
        if x + zw > r - margin and x > l + margin:
            x = l + margin
            y += row_h * cell[1] + zone_gap
            row_h = 0
            cols, _ = fit(len(group), max(cell[1], b - margin - y))
            zw = cols * cell[0]
        max_y = max(t + margin, b - margin - cell[1])
        for n, it in enumerate(group):
            c, rw = n % cols, n // cols
            px = min(r - margin - cell[0], x + c * cell[0])
            py = min(max_y, y + rw * cell[1])
            it["tx"], it["ty"] = max(l + margin, px), max(t + margin, py)
        row_h = max(row_h, -(-len(group) // cols))
        x += zw + zone_gap


def layout_columns(items: list[dict], work: tuple, cell: tuple, n_cols: int = 0,
                   margin: int = 14, cluster: bool = False) -> None:
    """Dock style: pinned to the RIGHT edge, top-down per column."""
    l, t, r, b = work
    rows = max(1, (b - t - 2 * margin) // cell[1])
    max_cols = max(1, (r - l - 2 * margin) // cell[0])
    if n_cols > 0:
        max_cols = min(max_cols, n_cols)
    seq = sort_same_kind(items) if cluster else items
    for n, it in enumerate(seq):
        c = min(max_cols - 1, n // rows)   # fill rightmost column first
        rw = n % rows
        x = max(l + margin, r - margin - cell[0] * (c + 1))
        it["tx"], it["ty"] = x, t + margin + rw * cell[1]


def snapshot(items: list[dict], path: Path | str, meta: dict | None = None) -> None:
    data = [{"name": it["name"], "x": it["x"], "y": it["y"]} for it in items]
    payload = {"version": 2, "meta": meta or {}, "items": data}
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, ensure_ascii=False), "utf-8")


def _load_snapshot(path: Path | str) -> tuple[list[dict], dict]:
    raw = json.loads(Path(path).read_text("utf-8"))
    if isinstance(raw, list):
        return raw, {}
    return list(raw.get("items") or []), dict(raw.get("meta") or {})


def snapshot_meta(path: Path | str) -> dict:
    _, meta = _load_snapshot(path)
    return meta


def restore(path: Path | str, items_by_name: dict[str, list[dict]]) -> list[tuple[int, int, int]]:
    """Return (listview_index, x, y) to restore; matches by name order."""
    data, _ = _load_snapshot(path)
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
