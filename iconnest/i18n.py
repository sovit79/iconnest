"""UI strings: English default + Korean, auto-detected from the OS UI language.

Every user-visible string goes through t(key) or cat_label(cat).  The store
build ships EN as the default language; KO is selected automatically on
Korean Windows (or via the language menu / config "lang").
"""
from __future__ import annotations

import ctypes

CATS = {
    "en": {
        "game": "Game", "program": "Program", "web": "Web", "document": "Document",
        "media": "Media", "archive": "Archive", "folder": "Folder",
        "personal": "Personal", "system": "System", "other": "Other",
    },
    "ko": {
        "game": "게임", "program": "프로그램", "web": "웹", "document": "문서",
        "media": "이미지/미디어", "archive": "압축", "folder": "폴더",
        "personal": "개인", "system": "시스템", "other": "기타",
    },
}

STR = {
    "en": {
        "title": "IconNest — Desktop Icon Organizer",
        "btn_scan": "Scan · Classify", "btn_web": "Scan + Web search",
        "btn_apply": "Apply layout", "btn_undo": "Undo",
        "lbl_shape": "Layout:", "mode_groups": "By category", "mode_grid": "Grid",
        "mode_column": "Right dock",        "chk_web": "Web search", "chk_cluster": "Cluster same kinds",
        "lbl_cols": "Columns:", "lbl_cell": "Cell:",
        "lbl_screen": "Screen:", "lbl_lang": "Language:",
        "screen_auto": "Auto (keep per screen)", "screen_n": "All on screen {n}",
        "btn_assign": "Categories per screen…",
        "col_cat": "Category", "col_src": "Basis", "col_name": "Name",
        "col_target": "Target",
        "status_ready": "Ready",
        "st_scanning": "Scanning…", "st_web": "Scanning with web search…",
        "st_arranging": "Arranging…", "st_scan_first": "Scan first",
        "st_applied": "{n} icons arranged — Undo available",
        "st_undone": "Restored {n} icon positions",
        "st_no_snap": "No snapshot to undo",
        "st_autostart_on": "Autostart on", "st_autostart_off": "Autostart off",
        "st_autostart_err": "Autostart failed: {e}", "st_tray_fail": "Tray start failed",
        "items_summary": "{n} icons — {detail}",
        "web_summary": " · web-classified {n} ({detail})",
        "web_badge": " ⌕web", "src_rule": "rule:{x}", "src_cache": "cache",
        "src_cache_web": "cache·web:{x}", "src_web": "web:{x}",
        "assign_title": "Place categories on a screen",
        "assign_hint": "Auto keeps each icon on the screen it is on now.",
        "assign_auto": "Auto", "assign_ok": "Apply", "assign_reset": "Reset all",
        "assign_close": "Close",
        "traytip_default": "IconNest — icon organizer",
        "traytip_last": "IconNest — last layout: {mode}",
        "btn_tray": "Minimize to tray · Quit",
        "m_scan": "Scan + classify (incl. web)", "m_groups": "Arrange by category",
        "m_grid": "Grid layout", "m_column": "Right dock layout", "m_undo": "Undo",
        "m_open": "Open IconNest window", "m_autostart": "Run at startup",
        "m_quit": "Quit",
        "mode_word": {"grid": "Grid", "column": "Dock", "groups": "Groups"},
    },
    "ko": {
        "title": "IconNest — 데스크톱 아이콘 정리",
        "btn_scan": "스캔 · 분류", "btn_web": "웹검색 포함",
        "btn_apply": "배열 적용", "btn_undo": "되돌리기",
        "lbl_shape": "모양:", "mode_groups": "분류별 그룹", "mode_grid": "격자",
        "mode_column": "오른쪽 열(도크)",        "chk_web": "웹검색", "chk_cluster": "같은 종류끼리 묶기",
        "lbl_cols": "격자 열:", "lbl_cell": "칸 크기:",
        "lbl_screen": "화면:", "lbl_lang": "언어:",
        "screen_auto": "자동 (각 화면 유지)", "screen_n": "전체 {n}번 화면에 배치",
        "btn_assign": "분류별 화면 배정…",
        "col_cat": "분류", "col_src": "근거", "col_name": "이름", "col_target": "대상",
        "status_ready": "준비",
        "st_scanning": "스캔 중...", "st_web": "웹검색 중...",
        "st_arranging": "배열 중...", "st_scan_first": "먼저 스캔하세요",
        "st_applied": "{n}개 아이콘 배열 완료 (되돌리기 가능)",
        "st_undone": "{n}개 위치 되돌림",
        "st_no_snap": "되돌릴 스냅샷이 없습니다",
        "st_autostart_on": "자동 실행 켜짐", "st_autostart_off": "자동 실행 꺼짐",
        "st_autostart_err": "자동 실행 실패: {e}", "st_tray_fail": "트레이 시작 실패",
        "items_summary": "{n}개 아이콘 — {detail}",
        "web_summary": " · 웹으로 분류 {n} ({detail})",
        "web_badge": " ⌕웹", "src_rule": "규칙:{x}", "src_cache": "캐시",
        "src_cache_web": "캐시·웹:{x}", "src_web": "웹:{x}",
        "assign_title": "분류를 놓을 화면 선택",
        "assign_hint": "자동으로 두면 각 아이콘은 지금 있는 화면에 유지됩니다.",
        "assign_auto": "자동", "assign_ok": "적용", "assign_reset": "전체 초기화",
        "assign_close": "닫기",
        "traytip_default": "IconNest — 아이콘 정리",
        "traytip_last": "IconNest — 마지막 배열: {mode}",
        "btn_tray": "트레이 상주 · 종료",
        "m_scan": "스캔·분류 (웹검색 포함)", "m_groups": "분류별 그룹 배열",
        "m_grid": "격자 배열", "m_column": "오른쪽 도크 배열", "m_undo": "되돌리기",
        "m_open": "IconNest 창 열기", "m_autostart": "부팅 시 자동 실행",
        "m_quit": "종료",
        "mode_word": {"grid": "격자", "column": "도크", "groups": "그룹"},
    },
}

LANG = "en"


def detect_lang() -> str:
    """Primary langid of the Windows UI language (0x12 = Korean)."""
    try:
        lid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return "ko" if (lid & 0x3FF) == 0x12 else "en"
    except Exception:
        return "en"


def set_lang(lang: str | None):
    global LANG
    LANG = lang if lang in STR else detect_lang()
    return LANG


def t(key: str, **fmt) -> str:
    s = STR[LANG].get(key, STR["en"].get(key, key))
    if isinstance(s, dict):
        return s
    return s.format(**fmt) if fmt else s


def cat_label(cat: str) -> str:
    return CATS[LANG].get(cat, CATS["en"].get(cat, cat))


def _web_ev(ev: str) -> str:
    """'game(12)' / 'inconclusive(g3/p2)' → readable 'Game (hits 12)'.
    ev is the part after 'web:'."""
    head, _, rest = ev.partition("(")
    n = rest.rstrip(")")
    label = cat_label(head) if head in CATS["en"] else head
    if head == "inconclusive":
        return ev
    return f"{label} {n}" if n else label


def src_label(src: str) -> str:
    """Machine provenance ('rule:target', 'web:game(5)', 'cache:web:game(5)')
    → localized, human-readable basis shown in the Basis column."""
    if src == "cache":
        return t("src_cache")
    if src.startswith("cache:web:"):
        return t("src_cache_web", x=_web_ev(src[len("cache:web:"):]))
    if src.startswith("cache:"):
        return t("src_cache") + " · " + src[len("cache:"):]
    if src.startswith("web:"):
        return t("src_web", x=_web_ev(src[4:]))
    if src.startswith("rule:"):
        return t("src_rule", x=src[5:])
    return src


def is_web(src: str) -> bool:
    return src.startswith("web:") or src.startswith("cache:web:")
