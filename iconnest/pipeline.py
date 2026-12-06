"""Pipeline: scan the live desktop, classify every icon (cache-first,
optional web pass), compute a layout, apply it to the ListView."""
from __future__ import annotations

import time
from pathlib import Path

from . import classify, desk, layout, resolve, win

APPDATA = Path.home() / "AppData" / "Roaming" / "IconNest"
CACHE = APPDATA / "categories.json"
SNAP = APPDATA / "snapshot.json"


# Localized names of shell system icons (compared lowercased).  Dynamic CLSID
# lookup would be perfect; this table covers the common store languages.
_SYSTEM_NAMES = {
    # en / ko
    "recycle bin", "휴지통", "제휴지통", "network", "네트워크", "control panel",
    "this pc", "my computer", "내 pc", "이 pc", "제어판",
    # ja / zh
    "ごみ箱", "ネットに接続されていないコンピューター", "コントロール パネル",
    "回收站", "网络", "控制面板", "此电脑", "计算机",
    # es / fr / de
    "papelera de reciclaje", "red", "panel de control", "este equipo", "este pc",
    "corbeille", "réseau", "panneau de configuration", "ce pc", "ce poste",
    "papierkorb", "netzwerk", "systemsteuerung", "dieser pc", "arbeitsplatz",
    # ru / pt / it
    "корзина", "сеть", "панель управления", "этот компьютер",
    "lixeira", "rede", "painel de controle", "este computador",
    "cestino", "rete", "pannello di controllo", "pc",
    # nl / pl / tr / vi
    "prullenbak", "netwerk", "configurationscherm", "deze pc",
    "kosz", "sieć", "panel sterowania", "ten komputer",
    "geri dönüşüm kutusu", "ağ", "denetim masası", "bu bilgisayar",
    "thùng rác", "mạng", "bảng điều khiển", "máy tính của tôi",
}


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
                # keep provenance: plain "cache" for rule hits, "cache:web:..."
                # when the original verdict came from a web search
                orig = str(cache[key].get("src", ""))
                src = "cache:web:" + orig[4:] if orig.startswith("web:") else "cache"
                cat, target = cache[key]["cat"], cache[key].get("target", "")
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
    d = desk.DesktopIcons()
    try:
        # monitor rects are screen coords; item coords are ListView-client
        ox, oy = d.window_origin()
        mons = [(l - ox, t - oy, r - ox, b - oy) for (l, t, r, b) in layout.monitors()]
        movable = [it for it in items if it["cat"] != "system"]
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
        moved = 0
        layout.snapshot(
            [{"name": it["name"], "x": it["x"], "y": it["y"]} for it in items], SNAP
        )
        d.set_auto_arrange(False)
        d.set_spacing(cell[0], cell[1])
        # Explorer's align-to-grid hard-snaps positions to a global node grid
        # (period = icon spacing, origin arbitrary). Arbitrary coords snap AND
        # oscillate. Fix: stage all items (clears target cells), read back one
        # anchor node, snap every target to that node lattice, then place —
        # writes to empty exact nodes land exactly.
        tg = [(it["index"], it["tx"], it["ty"]) for it in items if "tx" in it]
        cx, cy = cell
        x0, x1, y1 = mons[0][0], mons[-1][2], mons[-1][3]
        cap = max(4, int((x1 - x0) // cx) - 2)
        ys = y1 - 6 - cy
        sx = x0 + 18
        for k, (i, _tx, _ty) in enumerate(tg):
            row, col = divmod(k, cap)
            d.set_position(i, sx + col * cx, ys - row * cy)
        time.sleep(0.25)
        ax, ay = d.position(tg[0][0])
        snapped = [(i, ax + round((tx - ax) / cx) * cx,
                    ay + round((ty - ay) / cy) * cy) for i, tx, ty in tg]
        for i, tx, ty in snapped:
            d.set_position(i, tx, ty)
        time.sleep(0.25)
        for _fix in range(2):
            bad = []
            for i, tx, ty in snapped:
                gxi, gyi = d.position(i)
                if gxi != tx or gyi != ty:
                    bad.append((i, tx, ty))
            if not bad:
                break
            for i, tx, ty in bad:      # rare occupancy bump: retry once more
                d.set_position(i, tx, ty)
            time.sleep(0.2)
        moved = len(tg)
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
