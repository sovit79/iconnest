"""IconNest GUI: scan + classify + arrange the desktop, one click.

All user-visible strings go through i18n (EN default, KO auto-detected);
changing the language combobox rebuilds the UI in place.
"""
from __future__ import annotations

import argparse
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from . import i18n, layout, pipeline
from .i18n import cat_label, is_web, src_label, t

CONFIG = pipeline.APPDATA / "config.json"

CAT_COLOR = {
    "game": "#ff7a45", "program": "#4da3ff", "web": "#9d7bff",
    "document": "#ffd24d", "media": "#4dd6a8", "archive": "#c9a06c",
    "folder": "#7de08d", "personal": "#ff6b9d", "system": "#8a8f98",
    "other": "#b0b6bf",
}

BG, FG, CARD, MUTED = "#14161b", "#e8eaef", "#1d212a", "#8a8f98"
# Contrast-checked tokens (WCAG luminance ratios, see tests/test_contrast.py):
# white on ACCENT_BG 5.17:1, white on ACCENT_HOVER 6.70:1;
# every CAT_COLOR on SEL_BG >= 4.84:1 (system grey is the floor).
ACCENT_BG, ACCENT_FG, ACCENT_HOVER = "#2563eb", "#ffffff", "#1d4ed8"
SEL_BG = "#16233a"
FONT = ("Segoe UI", 10)
FONT_B = ("Segoe UI Semibold", 10)


def _asset_path(rel: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / rel


def _acquire_single_instance() -> int | None:
    """Create a per-user named mutex. Returns handle or None if already running."""
    import ctypes
    import ctypes.wintypes as wt
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, wt.BOOL, wt.LPCWSTR]
    k32.CreateMutexW.restype = ctypes.c_void_p
    k32.CloseHandle.argtypes = [ctypes.c_void_p]
    h = k32.CreateMutexW(None, False, "Local\\IconNest_SingleInstance_v1")
    err = ctypes.get_last_error()
    if h and err == 183:  # ERROR_ALREADY_EXISTS
        k32.CloseHandle(h)
        return None
    return h


class App:
    def __init__(self, root: tk.Tk, start_hidden: bool = False,
                 lang_override: str | None = None):
        self.root = root
        self.items: list[dict] = []
        self._row_item: dict[str, dict] = {}
        self.busy = False
        self.tray = None
        self.cfg = self._load_cfg()
        i18n.set_lang(lang_override if lang_override else self.cfg.get("lang"))
        self.n_mon = self._detect_monitors()
        self._apply_title()
        self._apply_icon()
        root.configure(bg=BG)
        w = max(640, int(self.cfg.get("win_w", 860)))
        h = max(420, int(self.cfg.get("win_h", 580)))
        root.geometry(f"{w}x{h}")
        self._style()
        self._make_vars()
        self.container = tk.Frame(root, bg=BG)
        self.container.pack(fill="both", expand=True)
        self._rebuild()
        root.protocol("WM_DELETE_WINDOW", self._on_close)
        if start_hidden:
            root.withdraw()
        else:
            root.after(80, self.scan)

    @staticmethod
    def _detect_monitors() -> int:
        try:
            return max(1, len(layout.monitors()))
        except Exception:
            return 1

    def _apply_icon(self):
        try:
            ico = _asset_path("assets/icon.ico")
            if ico.exists():
                self.root.iconbitmap(default=str(ico))
        except Exception:
            pass

    # ── config ─────────────────────────────────────────────────────────────
    def _load_cfg(self) -> dict:
        try:
            import json
            return json.loads(CONFIG.read_text("utf-8"))
        except Exception:
            return {}

    def save_cfg(self):
        """Must be called from the Tk main thread."""
        try:
            import json
            CONFIG.parent.mkdir(parents=True, exist_ok=True)
            win_w = int(self.cfg.get("win_w", 860))
            win_h = int(self.cfg.get("win_h", 580))
            try:
                if self.root.winfo_viewable():
                    cw, ch = self.root.winfo_width(), self.root.winfo_height()
                    if cw >= 400 and ch >= 300:
                        win_w, win_h = cw, ch
            except Exception:
                pass
            cfg = {
                "mode": self.mode.get(), "cols": self._int(self.cols, 6),
                "cellw": self._int(self.cellw, 120),
                "cellh": self._int(self.cellh, 112),
                "web_search": self.web_var.get(),
                "cluster": self.cluster_var.get(),
                "monitor_mode": self.monitor_mode.get(),
                "cat_screen": self.cat_screen,
                "lang": i18n.LANG,
                "win_w": win_w,
                "win_h": win_h,
            }
            self.cfg = cfg
            CONFIG.write_text(json.dumps(cfg, ensure_ascii=False), "utf-8")
        except Exception:
            pass

    @staticmethod
    def _int(var, default: int) -> int:
        try:
            return int(var.get())
        except Exception:
            return default

    def _apply_title(self):
        self.root.title(t("title"))

    # ── tk vars (survive a language rebuild) ───────────────────────────────
    def _make_vars(self):
        self.mode = tk.StringVar(value=self.cfg.get("mode", "groups"))
        self.web_var = tk.BooleanVar(value=bool(self.cfg.get("web_search", False)))
        self.cluster_var = tk.BooleanVar(value=bool(self.cfg.get("cluster", True)))
        self.cols = tk.StringVar(value=str(self.cfg.get("cols", 6)))
        self.cellw = tk.StringVar(value=str(self.cfg.get("cellw", 120)))
        self.cellh = tk.StringVar(value=str(self.cfg.get("cellh", 112)))
        self.monitor_mode = tk.IntVar(value=int(self.cfg.get("monitor_mode", -1)))
        self.cat_screen: dict[str, int] = {
            str(k): int(v) for k, v in (self.cfg.get("cat_screen") or {}).items()}

    def _screen_values(self) -> list[tuple[str, int]]:
        """(label, monitor index); -1 = auto (keep per screen)."""
        out = [(t("screen_auto"), -1)]
        for i in range(self.n_mon):
            out.append((t("screen_n", n=i + 1), i))
        return out

    # ── tray integration ───────────────────────────────────────────────────
    def start_tray(self):
        from . import tray as T
        if self.tray:
            return
        self.tray = T.Tray(on_action=self._tray_action, tooltip=t("traytip_default"))
        if not self.tray.start():
            self.tray = None
            self.say(t("st_tray_fail"))

    def _tray_action(self, name: str):
        if name in ("groups", "grid", "column"):
            self.root.after(0, lambda m=name: self._quick_arrange(m))
        elif name == "scan":
            self.root.after(0, lambda: self.scan(web=True))
        elif name == "undo":
            self.root.after(0, self.undo)
        elif name == "open":
            self.root.after(0, self.show_window)
        elif name == "autostart":
            self.root.after(0, self._toggle_autostart)
        elif name == "quit":
            self.root.after(0, self._quit_app)

    def _quit_app(self):
        self.save_cfg()
        if self.tray:
            self.tray.stop()
            self.tray = None
        self.root.destroy()

    def _toggle_autostart(self):
        from . import tray as T
        try:
            if T.is_msix_packaged():
                self.say(t("st_autostart_err",
                           e="Manage startup in Windows Settings > Apps > Startup"))
                return
            if getattr(sys, "frozen", False):
                cmd = f'"{sys.executable}" --tray'
            else:
                root_dir = Path(__file__).resolve().parent.parent
                pyw = root_dir / ".venv" / "Scripts" / "pythonw.exe"
                entry = root_dir / "launcher.py"
                cmd = f'"{pyw}" "{entry}" --tray'
            want = not T.autostart_enabled()
            T.autostart_set(want, cmd)
            if self.tray:
                self.tray.autostart = want
            self.say(t("st_autostart_on" if want else "st_autostart_off"))
        except Exception as e:
            self.say(t("st_autostart_err", e=e))

    def _quick_arrange(self, mode: str):
        self.mode.set(mode)
        if not self.items:
            self.scan(on_done=self.apply)
        else:
            self.apply()

    def show_window(self):
        self.root.deiconify()
        self.root.lift()
        try:
            import ctypes
            ctypes.windll.user32.SetForegroundWindow(self.root.winfo_id())
        except Exception:
            pass

    def _on_close(self):
        # X hides to tray when tray is active (never auto-arranges desktop!), quits otherwise
        if self.tray:
            self.save_cfg()
            self.root.withdraw()
        else:
            self._quit_app()

    # ── chrome ─────────────────────────────────────────────────────────────
    def _style(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        s.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=FG, rowheight=26, borderwidth=0)
        s.configure("Treeview.Heading", background="#232936", foreground=FG,
                    borderwidth=0)
        s.map("Treeview", background=[("selected", SEL_BG)])
        s.configure("TCombobox", fieldbackground=CARD, background=CARD,
                    foreground=FG, arrowcolor=FG)
        self.root.option_add("*TCombobox*Listbox.background", CARD)
        self.root.option_add("*TCombobox*Listbox.foreground", FG)
        self.root.option_add("*TCombobox*Listbox.selectBackground", SEL_BG)

    def _btn(self, parent, text, cmd, accent=False):
        return tk.Button(parent, text=text, command=cmd, relief="flat", bd=0,
                         font=FONT_B, bg=ACCENT_BG if accent else CARD,
                         fg=ACCENT_FG if accent else FG,
                         activebackground=ACCENT_HOVER if accent else "#272d3a",
                         activeforeground=ACCENT_FG if accent else FG,
                         padx=14, pady=7, cursor="hand2")

    def _lbl(self, parent, text):
        return tk.Label(parent, text=text, bg=BG, fg=MUTED, font=FONT)

    def _combo(self, parent, values, var, width=18):
        c = ttk.Combobox(parent, values=values, textvariable=var, width=width,
                         state="readonly")
        c.configure(font=FONT)
        return c

    def _spin(self, parent, var, lo, hi, width, inc=1):
        return tk.Spinbox(parent, from_=lo, to=hi, increment=inc,
                          textvariable=var, width=width, bg=CARD, fg=FG,
                          buttonbackground=CARD, insertbackground=FG,
                          relief="flat", font=FONT, command=self.save_cfg)

    def _rebuild(self):
        for w in self.container.winfo_children():
            w.destroy()
        self._toolbar()
        self._statusbar()
        self._traybar()
        self._body()

    def _toolbar(self):
        bar = tk.Frame(self.container, bg=BG)
        bar.pack(fill="x", padx=14, pady=(12, 6))
        self.b_scan = self._btn(bar, t("btn_scan"), lambda: self.scan())
        self.b_web = self._btn(bar, t("btn_web"), lambda: self.scan(web=True))
        self.b_apply = self._btn(bar, t("btn_apply"), self.apply, accent=True)
        self.b_undo = self._btn(bar, t("btn_undo"), self.undo)
        for i, b in enumerate((self.b_scan, self.b_web, self.b_apply, self.b_undo)):
            b.grid(row=0, column=i, padx=(0, 8), sticky="w")

        # row 1: shape radio + web check + grid params
        self._lbl(bar, t("lbl_shape")).grid(row=1, column=0, sticky="w", pady=(10, 0))
        box = tk.Frame(bar, bg=BG)
        box.grid(row=1, column=1, columnspan=3, sticky="w", pady=(8, 0))
        for text, val in ((t("mode_groups"), "groups"), (t("mode_grid"), "grid"),
                          (t("mode_column"), "column")):
            rb = tk.Radiobutton(box, text=text, value=val, variable=self.mode,
                                bg=BG, fg=FG, selectcolor=CARD,
                                activebackground=BG, activeforeground=FG,
                                font=FONT, command=self.save_cfg)
            rb.pack(side="left", padx=(0, 14))
        tk.Checkbutton(box, text=t("chk_web"), variable=self.web_var, bg=BG,
                       fg=MUTED, selectcolor=CARD, activebackground=BG,
                       activeforeground=FG, font=FONT,
                       command=self.save_cfg).pack(side="left", padx=(0, 14))
        tk.Checkbutton(box, text=t("chk_cluster"), variable=self.cluster_var, bg=BG,
                       fg=MUTED, selectcolor=CARD, activebackground=BG,
                       activeforeground=FG, font=FONT,
                       command=self.save_cfg).pack(side="left", padx=(0, 14))
        self._lbl(box, t("lbl_cols")).pack(side="left")
        self._spin(box, self.cols, 1, 12, 3).pack(side="left", padx=(4, 12))
        self._lbl(box, t("lbl_cell")).pack(side="left")
        self._spin(box, self.cellw, 80, 300, 4, inc=4).pack(side="left", padx=4)
        self._lbl(box, "x").pack(side="left")
        self._spin(box, self.cellh, 80, 300, 4, inc=4).pack(side="left", padx=4)

        # row 2: which screen + per-category dialog + language
        bar2 = tk.Frame(self.container, bg=BG)
        bar2.pack(fill="x", padx=14)
        self._lbl(bar2, t("lbl_screen")).pack(side="left")
        vals = self._screen_values()
        self._screen_map = {lab: mi for lab, mi in vals}
        cur = self.monitor_mode.get()
        lab_cur = next((l for l, mi in vals if mi == cur), vals[0][0])
        self._screen_var = tk.StringVar(value=lab_cur)
        c = self._combo(bar2, [l for l, _ in vals], self._screen_var, width=22)
        c.pack(side="left", padx=(6, 10))

        def on_screen(_e=None):
            self.monitor_mode.set(self._screen_map.get(self._screen_var.get(), -1))
            self.save_cfg()

        c.bind("<<ComboboxSelected>>", on_screen)
        self._btn(bar2, t("btn_assign"), self._assign_dialog).pack(side="left",
                                                                   padx=(0, 10))
        lang_codes = i18n.ORDER
        lang_disp = [i18n.NAMES[c] for c in lang_codes]
        lv = tk.StringVar(value=i18n.NAMES.get(i18n.LANG, "English"))
        cl = self._combo(bar2, lang_disp, lv, width=12)
        cl.pack(side="right")
        self._lbl(bar2, t("lbl_lang")).pack(side="right", padx=(0, 6))

        def on_lang(_e=None):
            lang = lang_codes[lang_disp.index(lv.get())] if lv.get() in lang_disp else "en"
            if lang == i18n.LANG:
                return
            i18n.set_lang(lang)
            self.save_cfg()
            self._apply_title()
            self._rebuild()
            if self.tray:
                self.tray.refresh_tip(t("traytip_default"))

        cl.bind("<<ComboboxSelected>>", on_lang)

    # ── category → screen dialog ───────────────────────────────────────────
    def _assign_dialog(self):
        self.n_mon = self._detect_monitors()
        top = tk.Toplevel(self.root)
        top.title(t("assign_title"))
        top.configure(bg=BG)
        top.transient(self.root)
        top.resizable(False, False)
        tk.Label(top, text=t("assign_hint"), bg=BG, fg=MUTED,
                 font=FONT).pack(anchor="w", padx=14, pady=(12, 6))
        vals = self._screen_values()
        labs = [l for l, _ in vals]
        smap = {l: mi for l, mi in vals}
        rows: list[tuple[str, tk.StringVar]] = []
        grid = tk.Frame(top, bg=BG)
        grid.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        present = {it["cat"] for it in self.items}
        cats = [c for c in layout.ORDER if not present or c in present] or list(layout.ORDER)
        for r, cat in enumerate(cats):
            self._lbl(grid, cat_label(cat)).grid(row=r, column=0, sticky="w",
                                                 padx=(0, 14), pady=3)
            mi = self.cat_screen.get(cat, -1)
            lab = next((l for l, m in vals if m == mi), labs[0])
            v = tk.StringVar(value=lab)
            self._combo(grid, labs, v, width=22).grid(row=r, column=1, pady=3)
            rows.append((cat, v))
        btns = tk.Frame(top, bg=BG)
        btns.pack(fill="x", padx=14, pady=(0, 12))

        def ok():
            for cat, v in rows:
                mi = smap.get(v.get(), -1)
                if mi >= 0:
                    self.cat_screen[cat] = mi
                else:
                    self.cat_screen.pop(cat, None)
            self.save_cfg()
            top.destroy()

        def reset():
            self.cat_screen.clear()
            self.save_cfg()
            top.destroy()

        self._btn(btns, t("assign_close"), top.destroy).pack(side="left")
        self._btn(btns, t("assign_reset"), reset).pack(side="right")
        self._btn(btns, t("assign_ok"), ok, accent=True).pack(side="right",
                                                              padx=(0, 6))

    # ── list / status ──────────────────────────────────────────────────────
    def _body(self):
        wrap = tk.Frame(self.container, bg=BG)
        wrap.pack(fill="both", expand=True, padx=14, pady=4)
        cols = ("cat", "src", "name", "target")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings")
        for cid, text, w in ((cols[0], t("col_cat"), 120),
                             (cols[1], t("col_src"), 130),
                             (cols[2], t("col_name"), 300),
                             (cols[3], t("col_target"), 240)):
            self.tree.heading(cid, text=text)
            self.tree.column(cid, width=w, anchor="w")
        for cat, color in CAT_COLOR.items():
            self.tree.tag_configure(cat, foreground=color)
        vs = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        self.tree.bind("<Button-3>", self._on_row_right_click)
        self.tree.pack(side="left", fill="both", expand=True)
        vs.pack(side="left", fill="y")
        if self.items:
            self._fill(self.items)

    def _on_row_right_click(self, event):
        row_id = self.tree.identify_row(event.y)
        if not row_id or row_id not in self._row_item:
            return
        self.tree.selection_set(row_id)
        item = self._row_item[row_id]
        if item.get("cat") == "system":
            return
        menu = tk.Menu(self.root, tearoff=0, bg=CARD, fg=FG,
                       activebackground=SEL_BG, activeforeground=FG)
        for cat in layout.ORDER:
            label = cat_label(cat)
            if cat == item.get("cat"):
                label = "✓ " + label
            menu.add_command(
                label=label,
                command=lambda it=item, c=cat: self._reassign_item(it, c),
            )
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def _reassign_item(self, item: dict, new_cat: str):
        item["cat"] = new_cat
        item["src"] = "manual"
        pipeline.set_manual_category(item["name"], new_cat)
        self._fill(self.items)

    def _statusbar(self):
        self.status = tk.Label(self.container, text=t("status_ready"), anchor="w",
                               bg="#0f1115", fg=MUTED, padx=12, pady=6,
                               font=("Segoe UI", 9))
        self.status.pack(fill="x", side="bottom")

    def _traybar(self):
        bar = tk.Frame(self.container, bg=BG)
        bar.pack(fill="x", side="bottom")
        self.b_tray = self._btn(bar, t("btn_tray"), self._quit_to_tray)
        self.b_tray.pack(side="right", padx=14, pady=4)

    def _quit_to_tray(self):
        self.start_tray()
        self.save_cfg()
        self.root.withdraw()

    # ── actions ────────────────────────────────────────────────────────────
    def say(self, text):
        try:
            self.root.after(0, lambda msg=text: self.status.config(text=msg))
        except Exception:
            pass

    def scan(self, web: bool = False, on_done=None):
        if self.busy:
            return
        self.busy = True
        use_web = bool(web or self.web_var.get())
        self.say(t("st_web") if use_web else t("st_scanning"))

        def work():
            try:
                items = pipeline.scan(use_web=use_web)
            except Exception as e:
                def on_err(err=e):
                    self.busy = False
                    self.say(f"Error: {err}")
                self.root.after(0, on_err)
                return

            def on_ok(res=items):
                self._fill(res)
                if on_done and res:
                    on_done()

            self.root.after(0, on_ok)

        threading.Thread(target=work, daemon=True).start()

    def _fill(self, items):
        from collections import Counter
        self.items = items
        self._row_item = {}
        if not hasattr(self, "tree"):
            self.busy = False
            return
        self.tree.delete(*self.tree.get_children())
        for it in sorted(items, key=lambda d: (d["cat"], d["name"])):
            tgt = str(it.get("path") or it.get("target") or "")
            badge = t("web_badge") if is_web(it["src"]) else ""
            iid = self.tree.insert("", "end", tags=(it["cat"],), values=(
                cat_label(it["cat"]) + badge, src_label(it["src"]),
                it["name"], tgt))
            self._row_item[iid] = it
        c = Counter(i["cat"] for i in items)
        summary = " · ".join(f"{cat_label(k)} {v}" for k, v in c.most_common())
        msg = t("items_summary", n=len(items), detail=summary)
        web_c = Counter(i["cat"] for i in items if is_web(i["src"]))
        if web_c:
            detail = " · ".join(f"{cat_label(k)} {v}" for k, v in web_c.most_common())
            msg += t("web_summary", n=sum(web_c.values()), detail=detail)
        self.say(msg)
        self.busy = False

    def apply(self):
        if self.busy:
            return
        if not self.items:
            self.say(t("st_scan_first"))
            return
        self.busy = True
        self.say(t("st_arranging"))
        cols = self._int(self.cols, 6)
        cell = (self._int(self.cellw, 120), self._int(self.cellh, 112))
        mode = self.mode.get()
        mon = self.monitor_mode.get()
        cat_screen = dict(self.cat_screen)
        cluster = bool(self.cluster_var.get())
        items_snap = list(self.items)

        def work():
            try:
                n = pipeline.apply_layout(items_snap, mode=mode, cols=cols, cell=cell,
                                          monitor_mode=mon, cat_screen=cat_screen,
                                          cluster=cluster)
            except Exception as e:
                def on_err(err=e):
                    self.busy = False
                    self.say(f"Error: {err}")
                self.root.after(0, on_err)
                return

            def on_ok(count=n):
                self.say(t("st_applied", n=count))
                self.busy = False
                self.save_cfg()
                if self.tray:
                    self.tray.refresh_tip(t("traytip_last",
                                             mode=i18n.mode_word(mode)))

            self.root.after(0, on_ok)

        threading.Thread(target=work, daemon=True).start()

    def undo(self):
        if self.busy:
            return
        self.busy = True

        def work():
            try:
                n = pipeline.undo()
                msg = t("st_undone", n=n)
            except FileNotFoundError:
                msg = t("st_no_snap")
            except Exception as e:
                msg = f"Error: {e}"

            def on_done(text=msg):
                self.say(text)
                self.busy = False

            self.root.after(0, on_done)

        threading.Thread(target=work, daemon=True).start()


def main():
    from . import tray as T
    ap = argparse.ArgumentParser("iconnest")
    ap.add_argument("--tray", action="store_true", help="start hidden in tray")
    ap.add_argument("--lang", choices=list(i18n.STR), help="override UI language")
    args, _ = ap.parse_known_args()

    mutex = _acquire_single_instance()
    if mutex is None:
        if not args.tray:
            T.notify_existing_instance()
        return

    try:
        root = tk.Tk()
        app = App(root, start_hidden=args.tray, lang_override=args.lang)
        app.start_tray()          # tray always on; X hides to it
        if args.tray:
            app.scan()            # silent background pass keeps cache warm
        root.mainloop()
    finally:
        if mutex:
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.CloseHandle.argtypes = [ctypes.c_void_p]
            k32.CloseHandle(mutex)


if __name__ == "__main__":
    main()
