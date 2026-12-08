"""Pipeline: scan the live desktop, classify every icon (cache-first,
optional web pass), compute a layout, apply it to the ListView."""
from __future__ import annotations

import ctypes
import os
import time
from pathlib import Path

from . import classify, desk, layout, resolve, win

APPDATA = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming")) / "IconNest"
CACHE = APPDATA / "categories.json"
SNAP = APPDATA / "snapshot.json"


# Localized names of shell system icons (compared lowercased).  Dynamic CLSID
# lookup would be perfect; this table covers the common store languages.
_SYSTEM_NAMES = {
    # en / ko
    "recycle bin", "휴지통", "network", "네트워크", "control panel",
    "this pc", "my computer", "내 pc", "이 pc", "제어판",
    # ja / zh
    "ごみ箱", "ネットワーク", "コントロール パネル", "pc",
    "回收站", "网络", "控制面板", "此电脑", "计算机",
    # es / fr / de
    "papelera de reciclaje", "red", "panel de control", "este equipo", "este pc",
    "corbeille", "réseau", "panneau de configuration", "ce pc", "ce poste",
    "papierkorb", "netzwerk", "systemsteuerung", "dieser pc", "arbeitsplatz",
    # ru / pt / it
    "корзина", "сеть", "панель управления", "этот компьютер",
    "lixeira", "rede", "painel de controle", "este computador",
    "cestino", "rete", "pannello di controllo",
    # nl / pl / tr / vi
    "prullenbak", "netwerk", "configurationscherm", "deze pc",
    "kosz", "sieć", "panel sterowania", "ten komputer",
    "geri dönüşüm kutusu", "ağ", "denetim masası", "bu bilgisayar",
    "thùng rác", "mạng", "bảng điều khiển", "máy tính của tôi",
}


def set_manual_category(name: str, cat: str) -> None:
    """Persist a user-chosen category override in the cache."""
    key = name.strip().lower()
    if not key:
        return
    cache = classify.load_cache(CACHE)
    rec = dict(cache.get(key) or {})
    rec["cat"] = cat
    rec["src"] = "manual"
    cache[key] = rec
    classify.save_cache(CACHE, cache)


def clear_cache() -> None:
    """Remove cached classifications so the next scan classifies fresh."""
    try:
        CACHE.unlink(missing_ok=True)
    except OSError:
        pass


def scan(use_web: bool = False) -> list[dict]:
    """Live desktop items with name, path, target, category."""
    desk.enable_dpi_awareness()
    with desk.DesktopIcons() as d, resolve.com_scope():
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
            cached = cache.get(key) if key != "_meta" else None
            if isinstance(cached, dict) and "cat" in cached:
                # keep provenance: plain "cache" for rule hits, "cache:web:..."
                # when the original verdict came from a web search, "manual" for user edits
                orig = str(cached.get("src", ""))
                if orig == "manual":
                    src = "manual"
                elif orig.startswith("web:"):
                    src = "cache:web:" + orig[4:]
                else:
                    src = "cache"
                cat, target = cached["cat"], cached.get("target", "")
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
                key = it["name"].strip().lower()
                cached_src = str((cache.get(key) or {}).get("src", ""))
                if cached_src == "manual" or cached_src.startswith("web:"):
                    continue
                if it["src"] in ("rule:default",) or it["cat"] == "personal":
                    c, ev = classify.web_classify(it["name"])
                    if c:
                        it["cat"], it["src"] = c, ev
                        cache[key] = {**cache.get(key, {}), "cat": c, "src": ev}
                    elif ev.startswith("web:inconclusive"):
                        # negative-cache inconclusive lookups so repeat scans don't re-query DDG
                        cache[key] = {**cache.get(key, {}), "src": ev}
        classify.save_cache(CACHE, cache)
        return items


def _live_monitors(ox: int, oy: int) -> list[tuple[int, int, int, int]]:
    raw = layout.monitors()
    if not raw:
        u = ctypes.windll.user32
        raw = [(0, 0, u.GetSystemMetrics(0) or 1920, u.GetSystemMetrics(1) or 1080)]
    return [(l - ox, t - oy, r - ox, b - oy) for (l, t, r, b) in raw]


def _stage_and_place(d: desk.DesktopIcons, tg: list[tuple[int, int, int]],
                     stage_mon: tuple[int, int, int, int],
                     cell: tuple[int, int], snap_to_grid: bool = True) -> dict[int, tuple[int, int]]:
    """Stage icons to clear target cells, optionally snap to Explorer's grid,
    then place and retry any collision bumps. Returns final {index: (x, y)}."""
    if not tg:
        return {}
    cx, cy = max(1, cell[0]), max(1, cell[1])
    x0, y0, x1, y1 = stage_mon
    cap = max(4, int((x1 - x0) // cx) - 1)
    ys = max(y0 + 6, y1 - 6 - cy)
    sx = x0 + 18
    for k, (i, _tx, _ty) in enumerate(tg):
        row, col = divmod(k, cap)
        d.set_position(i, sx + col * cx, max(y0 + 6, ys - row * cy))
    time.sleep(0.25)
    if snap_to_grid:
        ax, ay = d.position(tg[0][0])
        placed = [(i, ax + round((tx - ax) / cx) * cx,
                   ay + round((ty - ay) / cy) * cy) for i, tx, ty in tg]
    else:
        placed = list(tg)
    for i, tx, ty in placed:
        d.set_position(i, tx, ty)
    time.sleep(0.25)
    for _fix in range(2):
        bad = []
        for i, tx, ty in placed:
            gxi, gyi = d.position(i)
            if gxi != tx or gyi != ty:
                bad.append((i, tx, ty))
        if not bad:
            break
        for i, tx, ty in bad:      # rare occupancy bump: retry once more
            d.set_position(i, tx, ty)
        time.sleep(0.2)
    return {i: d.position(i) for i, _tx, _ty in placed}


def _match_live_indices(d: desk.DesktopIcons, items: list[dict]) -> list[dict]:
    """Re-match items against live ListView indices/positions by display name."""
    by_name: dict[str, list[tuple[int, int, int]]] = {}
    for i in range(d.count()):
        nm = d.name(i)
        if nm:
            x, y = d.position(i)
            by_name.setdefault(nm, []).append((i, x, y))
    seen: dict[str, int] = {}
    matched = []
    for it in items:
        nm = it["name"]
        k = seen.get(nm, 0)
        seen[nm] = k + 1
        lst = by_name.get(nm)
        if lst and k < len(lst):
            idx, x, y = lst[k]
            it["index"], it["x"], it["y"] = idx, x, y
            it.pop("tx", None)
            it.pop("ty", None)
            matched.append(it)
    return matched


def apply_layout(items: list[dict], mode: str = "groups", cols: int = 6,
                 cell: tuple[int, int] = (120, 112), monitor_mode: int = -1,
                 cat_screen: dict[str, int] | None = None,
                 cluster: bool = True) -> int:
    """Compute targets per monitor, snapshot, then move. Returns moved count.

    monitor_mode: -1 = each monitor keeps its own icons (auto split);
                  0..N-1 = pull everything onto that monitor.
    cat_screen:   {category: monitor index} overrides for single-screen picks.
    cluster:      keep same-kind icons adjacent even in grid/dock modes.
    """
    desk.enable_dpi_awareness()
    with desk.DesktopIcons() as d:
        live_items = _match_live_indices(d, items)
        if not live_items:
            return 0
        # monitor rects are screen coords; item coords are ListView-client
        ox, oy = d.window_origin()
        mons = _live_monitors(ox, oy)
        movable = [it for it in live_items if it["cat"] != "system"]
        if not movable:
            return 0
        if monitor_mode < 0 and not cat_screen:
            per = layout.assign_monitors(movable, mons)
        else:
            per = layout.assign_monitors_forced(movable, mons, monitor_mode,
                                                cat_screen)
        for mi, group in per.items():
            if not group:
                continue
            if mode == "grid":
                layout.layout_grid(group, mons[mi], cols, cell, cluster=cluster)
            elif mode == "column":
                layout.layout_columns(group, mons[mi], cell, cluster=cluster)
            else:
                layout.layout_groups(group, mons[mi], cell, cluster=cluster)
        tg = [(it["index"], it["tx"], it["ty"]) for it in live_items if "tx" in it]
        if not tg:
            return 0
        prev_auto = d.auto_arrange()
        prev_spacing = d.get_spacing()
        layout.snapshot(
            [{"name": it["name"], "x": it["x"], "y": it["y"]} for it in live_items],
            SNAP,
            meta={"auto_arrange": prev_auto, "spacing": list(prev_spacing)},
        )
        d.set_auto_arrange(False)
        d.set_spacing(cell[0], cell[1])
        # Explorer's align-to-grid hard-snaps positions to a global node grid
        # (period = icon spacing, origin arbitrary). Arbitrary coords snap AND
        # oscillate. Fix: stage all items on primary monitor (clears target
        # cells), read back one anchor node, snap every target to that node
        # lattice, then place — writes to empty exact nodes land exactly.
        landed = _stage_and_place(d, tg, mons[0], cell, snap_to_grid=True)
        for it in live_items:
            if it["index"] in landed:
                it["x"], it["y"] = landed[it["index"]]
        return len(tg)


def undo() -> int:
    desk.enable_dpi_awareness()
    with desk.DesktopIcons() as d:
        by_name: dict[str, list[dict]] = {}
        for i in range(d.count()):
            by_name.setdefault(d.name(i), []).append({"index": i})
        targets = layout.restore(SNAP, by_name)
        meta = layout.snapshot_meta(SNAP)
        if not targets:
            return 0
        d.set_auto_arrange(False)
        spacing = meta.get("spacing")
        if isinstance(spacing, (list, tuple)) and len(spacing) == 2 and spacing[0] > 0 and spacing[1] > 0:
            d.set_spacing(int(spacing[0]), int(spacing[1]))
            cell = (int(spacing[0]), int(spacing[1]))
        else:
            cur = d.get_spacing()
            cell = (cur[0] or 120, cur[1] or 112)
        ox, oy = d.window_origin()
        mons = _live_monitors(ox, oy)
        _stage_and_place(d, targets, mons[0], cell, snap_to_grid=False)
        if meta.get("auto_arrange"):
            d.set_auto_arrange(True)
        return len(targets)
