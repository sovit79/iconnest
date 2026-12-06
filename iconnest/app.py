"""IconNest GUI: scan + classify + arrange the desktop, one click."""
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk

from . import pipeline
from .layout import LABEL_KO

CAT_COLOR = {
    "game": "#ff7a45", "program": "#4da3ff", "web": "#9d7bff",
    "document": "#ffd24d", "media": "#4dd6a8", "archive": "#c9a06c",
    "folder": "#7de08d", "personal": "#ff6b9d", "system": "#8a8f98",
    "other": "#b0b6bf",
}

BG, FG, CARD, MUTED = "#14161b", "#e8eaef", "#1d212a", "#8a8f98"


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.items: list[dict] = []
        self.busy = False
        root.title("IconNest — 데스크톱 아이콘 정리")
        root.configure(bg=BG)
        root.geometry("760x560")
        self._style()
        self._toolbar()
        self._body()
        self._statusbar()
        root.after(80, self.scan)

    def _style(self):
        s = ttk.Style(self.root)
        s.theme_use("clam")
        s.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=FG, rowheight=26, borderwidth=0)
        s.configure("Treeview.Heading", background="#232936", foreground=FG,
                    borderwidth=0)
        s.map("Treeview", background=[("selected", "#2f4a6e")])
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", background=CARD, foreground=MUTED)

    def _btn(self, parent, text, cmd, accent=False):
        b = tk.Button(parent, text=text, command=cmd, relief="flat", bd=0,
                      font=("Segoe UI Semibold", 10),
                      bg="#3f8cff" if accent else CARD, fg=FG,
                      activebackground="#5a9dff" if accent else "#272d3a",
                      activeforeground=FG, padx=14, pady=7, cursor="hand2")
        return b

    def _toolbar(self):
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=14, pady=(12, 6))
        self.b_scan = self._btn(bar, "스캔 · 분류", self.scan)
        self.b_web = self._btn(bar, "웹검색 포함", lambda: self.scan(web=True))
        self.b_apply = self._btn(bar, "배열 적용", self.apply, accent=True)
        self.b_undo = self._btn(bar, "되돌리기", self.undo)
        for i, b in enumerate((self.b_scan, self.b_web, self.b_apply, self.b_undo)):
            b.grid(row=0, column=i, padx=(0, 8), sticky="w")

        tk.Label(bar, text="모양:", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=(10, 0))
        self.mode = tk.StringVar(value="groups")
        box = tk.Frame(bar, bg=BG)
        box.grid(row=1, column=1, columnspan=3, sticky="w", pady=(8, 0))
        for text, val in (("분류별 그룹", "groups"), ("격자", "grid"),
                          ("오른쪽 열(도크)", "column")):
            rb = tk.Radiobutton(box, text=text, value=val, variable=self.mode,
                                bg=BG, fg=FG, selectcolor=CARD,
                                activebackground=BG, activeforeground=FG,
                                font=("Segoe UI", 10))
            rb.pack(side="left", padx=(0, 14))
        tk.Label(box, text="격자 열:", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="left")
        self.cols = tk.Spinbox(box, from_=1, to=12, width=3,
                               bg=CARD, fg=FG, buttonbackground=CARD,
                               insertbackground=FG, relief="flat")
        self.cols.delete(0, "end")
        self.cols.insert(0, "6")
        self.cols.pack(side="left", padx=(4, 12))
        tk.Label(box, text="칸 크기:", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="left")
        self.cellw = tk.Spinbox(box, from_=80, to=300, increment=4, width=4,
                                bg=CARD, fg=FG, buttonbackground=CARD,
                                insertbackground=FG, relief="flat")
        self.cellw.delete(0, "end")
        self.cellw.insert(0, "120")
        self.cellw.pack(side="left", padx=4)
        tk.Label(box, text="x", bg=BG, fg=MUTED).pack(side="left")
        self.cellh = tk.Spinbox(box, from_=80, to=300, increment=4, width=4,
                                bg=CARD, fg=FG, buttonbackground=CARD,
                                insertbackground=FG, relief="flat")
        self.cellh.delete(0, "end")
        self.cellh.insert(0, "112")
        self.cellh.pack(side="left", padx=4)

    def _body(self):
        wrap = tk.Frame(self.root, bg=BG)
        wrap.pack(fill="both", expand=True, padx=14, pady=4)
        cols = ("cat", "src", "name", "target")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings")
        for cid, text, w in ((cols[0], "분류", 90), (cols[1], "근거", 110),
                             (cols[2], "이름", 300), (cols[3], "대상", 240)):
            self.tree.heading(cid, text=text)
            self.tree.column(cid, width=w, anchor="w")
        for cat, color in CAT_COLOR.items():
            self.tree.tag_configure(cat, foreground=color)
        vs = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vs.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vs.pack(side="left", fill="y")

    def _statusbar(self):
        self.status = tk.Label(self.root, text="준비", anchor="w", bg="#0f1115",
                               fg=MUTED, padx=12, pady=6, font=("Segoe UI", 9))
        self.status.pack(fill="x", side="bottom")

    # ── actions ────────────────────────────────────────────────────────────
    def say(self, text):
        self.root.after(0, lambda: self.status.config(text=text))

    def scan(self, web: bool = False):
        if self.busy:
            return
        self.busy = True
        self.say("웹검색 중..." if web else "스캔 중...")

        def work():
            items = pipeline.scan(use_web=web)
            self.root.after(0, lambda: self._fill(items))
        threading.Thread(target=work, daemon=True).start()

    def _fill(self, items):
        self.items = items
        self.tree.delete(*self.tree.get_children())
        for it in sorted(items, key=lambda t: (t["cat"], t["name"])):
            tgt = str(it.get("path") or it.get("target") or "")
            self.tree.insert("", "end", tags=(it["cat"],), values=(
                LABEL_KO.get(it["cat"], it["cat"]), it["src"], it["name"], tgt))
        from collections import Counter
        c = Counter(i["cat"] for i in items)
        summary = " · ".join(f"{LABEL_KO.get(k, k)} {v}" for k, v in c.most_common())
        self.say(f"{len(items)}개 아이콘 — {summary}")
        self.busy = False

    def apply(self):
        if self.busy or not self.items:
            self.say("먼저 스캔하세요")
            return
        self.busy = True
        self.say("배열 중...")
        try:
            cols = int(self.cols.get())
            cell = (int(self.cellw.get()), int(self.cellh.get()))
        except ValueError:
            cols, cell = 6, (120, 112)

        def work():
            n = pipeline.apply_layout(self.items, mode=self.mode.get(),
                                      cols=cols, cell=cell)
            self.say(f"{n}개 아이콘 배열 완료 (되돌리기 가능)")
            self.busy = False
        threading.Thread(target=work, daemon=True).start()

    def undo(self):
        if self.busy:
            return
        self.busy = True

        def work():
            try:
                n = pipeline.undo()
                self.say(f"{n}개 위치 되돌림")
            except FileNotFoundError:
                self.say("되돌릴 스냅샷이 없습니다")
            self.busy = False
        threading.Thread(target=work, daemon=True).start()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
