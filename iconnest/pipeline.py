"""Pipeline: scan the live desktop, classify every icon (cache-first,
optional web pass), compute a layout, apply it to the ListView."""
from __future__ import annotations

import time
from pathlib import Path

from . import classify, desk, layout, resolve, win

APPDATA = Path.home() / "AppData" / "Roaming" / "IconNest"
CACHE = APPDATA / "categories.json"
SNAP = APPDATA / "snapshot.json"


_SYSTEM_NAMES = {"휴지통", "recycle bin", "제휴지통", "network", "네트워크", "control panel"}


def scan(use_web: bool = False) -> list[dict]:
    """Live desktop items with name, path, target, category."""
    desk.enable_dpi_awareness()
    d = desk.DesktopIcons()
    try:
        n = d.count()
        table = resolve.list_files()
        used: set[Path] = set()
        cache = classify.load_cache(CACHE)
        items = []
        for i in range(n):
            name = d.name(i)
            if not name:
                continue
            x, y = d.position(i)
            if name.strip().lower() in _SYSTEM_NAMES and not resolve.match_exists(name, table):
                items.append({"index": i, "name": name, "x": x, "y": y, "cat": "system",
                              "src": "rule:system", "path": None, "target": ""})
                continue
            path = resolve.match_path(name, table, used)
            key = name.strip().lower()
            if key in cache and "cat" in cache[key]:
                cat, src = cache[key]["cat"], "cache"
                target = cache[key].get("target", "")
            else:
                target = resolve.shortcut_target(path) if path else ""
                is_dir = bool(path and path.is_dir())
                info = win.file_version_info(target) if target else {}
                reg = win.registry_match(name)
                cat, src = classify.rule_classify(name, path, target, is_dir, info, reg)
                cache[key] = {"cat": cat, "src": src, "target": target,
                              "path": str(path) if path else ""}
            items.append({"index": i, "name": name, "x": x, "y": y,
                          "cat": cat, "src": src, "path": path, "target": target})
        # web pass for items the rules couldn't place confidently
        if use_web:
            for it in items:
                if it["src"] in ("rule:default",) or it["cat"] == "personal":
                    key = it["name"].strip().lower()
                    c, ev = classify.web_classify(it["name"])
                    if c:
                        it["cat"], it["src"] = c, ev
                        cache[key] = {**cache.get(key, {}), "cat": c, "src": ev}
        classify.save_cache(CACHE, cache)
        return items
    finally:
        d.close()


def apply_layout(items: list[dict], mode: str = "groups", cols: int = 6,
                 cell: tuple[int, int] = (120, 112)) -> int:
    """Compute targets per monitor, snapshot, then move. Returns moved count."""
    desk.enable_dpi_awareness()
    d = desk.DesktopIcons()
    try:
        # monitor rects are screen coords; item coords are ListView-client
        ox, oy = d.window_origin()
        mons = [(l - ox, t - oy, r - ox, b - oy) for (l, t, r, b) in layout.monitors()]
        movable = [it for it in items if it["cat"] != "system"]
        per = layout.assign_monitors(movable, mons)
        for mi, group in per.items():
            if not group:
                continue
            if mode == "grid":
                layout.layout_grid(group, mons[mi], cols, cell)
            elif mode == "column":
                layout.layout_columns(group, mons[mi], cell)
            else:
                layout.layout_groups(group, mons[mi], cell)
        moved = 0
        layout.snapshot(
            [{"name": it["name"], "x": it["x"], "y": it["y"]} for it in items], SNAP
        )
        d.set_auto_arrange(False)
        d.set_spacing(cell[0], cell[1])
        for it in items:
            if "tx" not in it:
                continue
            d.set_position(it["index"], it["tx"], it["ty"])
            moved += 1
        time.sleep(0.35)
        return moved
    finally:
        d.close()


def undo() -> int:
    desk.enable_dpi_awareness()
    d = desk.DesktopIcons()
    try:
        by_name: dict[str, list[dict]] = {}
        for i in range(d.count()):
            by_name.setdefault(d.name(i), []).append({"index": i})
        n = 0
        for idx, x, y in layout.restore(SNAP, by_name):
            d.set_position(idx, x, y)
            n += 1
        return n
    finally:
        d.close()
