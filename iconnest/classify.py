"""Classify desktop icons into categories with metadata + cache + optional web search.

Categories: game, program, document, media, archive, folder, personal, web, other.
The result of every classification (rule-based OR web/LLM) is written to a JSON
cache keyed by the icon's display name so the next run is instant and offline.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from . import win

# extension -> category
_EXT_MAP = {
    "document": {"doc", "docx", "pdf", "txt", "rtf", "odt", "xls", "xlsx", "csv",
                 "ppt", "pptx", "md", "one", "vsd", "odp", "ods", "pages"},
    "media": {"jpg", "jpeg", "png", "gif", "bmp", "webp", "heic", "mp4", "mkv",
              "mov", "avi", "mp3", "wav", "flac", "m4a", "psd", "ai", "blend"},
    "archive": {"zip", "rar", "7z", "tar", "gz", "bz2", "iso"},
    "web": {"url", "website"},
    "program": {"exe", "msi", "bat", "cmd", "lnk", "msixbundle", "appx"},
}

# known game publishers / launchers seen in PE CompanyName or install path
_GAME_TOKENS = {
    "valve", "electronic arts", "ubisoft entertainment", "rockstar", "blizzard",
    "riot games", "bethesda", "capcom", "square enix",
    "bandai namco", "sega", "koei", "fromsoftware", "from software", "cd projekt",
    "rockstar games", "activision publishing", "battle.net", "ea.com", "ea games",
    "miHoYo", "hoyoverse", "supercell", "igg", "garena",
    "nintendo", "wargaming", "smilegate",
    "krafton", "nexon", "ncsoft", "엔씨소프트", "크래프톤",
}
# game launchers/clients are programs, not games themselves
_LAUNCHER_RE = re.compile(
    r"(?i)(launcher|steam$|steam\b|ubisoft connect|epic games|battle\.net|"
    r"riot client|ea app|battle.net app|game hub|origin|galaxy|bluestacks|"
    r"studio|console|multi-instance|업데이터|로그인 관리자)"
)
_GAME_PATH_TOKENS = {"\\steam\\steamapps", "\\steamlibrary", "\\battle.net\\apps",
                     "\\riot games", "appdata\\local\\programs\\minecraft",
                     "\\epic games\\"}
_GAME_NAME_TOKENS = {
    "steam", "minecraft", "roblox", "fortnite", "league of legends", "valorant",
    "diablo", "world of warcraft", "starcraft", "오버워치", "배틀그라운드",
    "검은사막", "아이온", "path of exile", "vampire survivors",
    "factorio", "ghost recon", "assassin", "witcher", "elden ring", "dark souls",
    "baldur", "cyberpunk", "gta", "red dead", "call of duty", "apex legends",
    "원신", "붕괴", "명조", "포트나이트", "나이트 크로우", "크로노 오디세이",
    "로스트아크", "서든어택", "발로란트", "카트라이더", "메이플스토리",
    "던전앤파이터", "블레이드 앤 소울",
}
# things that are NOT games even if they match a loose token
_NOT_GAME = {"steam community", "crack", "keygen", "patch notes", "directx",
             "visual c++", ".net", "vcredist", "webview", "redist"}

_GAME_EXT_HINT = {".exe"}  # single-file portable games

_DOC_NAME_RE = re.compile(
    r"(?i)(자료|서류|회생|대출|거래|세금|영수증|보고서|계약|신청서|신청|등록|명세서|"
    r"성적표|이력서|증명|청구서|"
    r"invoice|resume|contract|report|tax|cert|license|"
    r"請求書|領収書|報告書|履歴書|契約書|証明書|見積書|申告書|"
    r"发票|合同|报告|简历|证明|申请|清单|报销|"
    r"factura|contrato|informe|curr[ií]culum|recibo|solicitud|"
    r"rechnung|vertrag|bericht|bewerbung|bescheinigung|steuer|"
    r"fattura|ricevuta|relazione|domanda|"
    r"фактура|счет-фактура|договор|отчет|отчёт|резюме|справка|заявление|"
    r"nota fiscal|recibo|relat[oó]rio|curr[ií]culo|"
    r"facture|contrat|rapport|re[cç]u|demande|imp[oô]t)"
)


def category_of_ext(suffix: str) -> str | None:
    ext = suffix.lower().lstrip(".")
    for cat, exts in _EXT_MAP.items():
        if ext in exts:
            return cat
    return None


def _is_game(name: str, target: str, info: dict, reg: dict) -> bool:
    """Decide game vs program from multiple signals."""
    low = (name or "").lower()
    tg = (target or "").lower()
    if _LAUNCHER_RE.search(name or ""):
        return False  # clients/stores that run games are programs themselves
    text_blob = " ".join([low, tg, (info.get("company") or "").lower(),
                          (reg.get("publisher") or "").lower(),
                          (info.get("product") or "").lower()])
    if any(x in text_blob for x in _NOT_GAME):
        return False
    if "steam://rungameid" in tg or "epicgames://" in tg or "battlenet://" in tg:
        return True
    if any(t.lower() in tg for t in _GAME_PATH_TOKENS):
        return True
    if any(t.lower() in text_blob for t in _GAME_TOKENS):
        return True
    if any(t in low for t in _GAME_NAME_TOKENS):
        return True
    return False


def rule_classify(name: str, path: Path | None, target: str, is_dir: bool,
                  info: dict, reg: dict) -> tuple[str, str]:
    """Return (category, source) from local metadata only. Fast path."""
    if is_dir:
        # folders: personal docs vs generic folder
        if _DOC_NAME_RE.search(name):
            return "document", "rule:folder-name"
        return "folder", "rule:folder"
    if target:
        if _is_game(name, target, info, reg):
            return "game", "rule:target"
        tg_low = target.lower()
        if tg_low.startswith(("http://", "https://")) or (
            path and path.suffix.lower() in (".url", ".website")
        ):
            return "web", "rule:url"
        tgt_ext_cat = category_of_ext(Path(target).suffix)
        if tgt_ext_cat and tgt_ext_cat != "program":
            return tgt_ext_cat, "rule:target-ext"
        return "program", "rule:target"
    ext_cat = category_of_ext(path.suffix) if path else None
    # Non-executable file extensions (documents, media, archives, web) win over
    # loose game-name heuristics (e.g. "원신 공략.pdf", "배틀그라운드.mp4").
    if ext_cat and ext_cat != "program":
        return ext_cat, "rule:ext"
    if _is_game(name, "", info, reg):
        return "game", "rule:name"
    if path and path.suffix.lower() == ".exe":
        return "program", "rule:exe"
    if ext_cat == "program":
        return "program", "rule:ext"
    if _DOC_NAME_RE.search(name):
        return "document", "rule:name"
    if name.lower().endswith((".rdp", ".ini", ".cfg", ".json")):
        return "document", "rule:config"
    return "personal", "rule:default"


# ── cache ──────────────────────────────────────────────────────────────────
CACHE_VERSION = 2


def load_cache(cache_path: Path) -> dict:
    if cache_path and cache_path.exists():
        try:
            data = json.loads(cache_path.read_text("utf-8"))
            if not isinstance(data, dict):
                return {}
            meta = data.get("_meta")
            if isinstance(meta, dict) and meta.get("version") == CACHE_VERSION:
                return data
            # Schema/rule version upgraded: preserve manual user overrides only
            kept = {
                k: v for k, v in data.items()
                if k != "_meta" and isinstance(v, dict) and v.get("src") == "manual"
            }
            kept["_meta"] = {"version": CACHE_VERSION}
            return kept
        except Exception:
            pass
    return {"_meta": {"version": CACHE_VERSION}}


def save_cache(cache_path: Path, cache: dict) -> None:
    if cache_path:
        cache["_meta"] = {"version": CACHE_VERSION}
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1), "utf-8")


# ── optional web search (DuckDuckGo HTML, no key) ──────────────────────────
_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) IconNest/1.2"


def web_classify(name: str, timeout: float = 6.0) -> tuple[str | None, str]:
    """Best-effort category via DuckDuckGo. Returns (category|None, evidence)."""
    q = urllib.parse.quote(f"{name} (software OR game OR app)")
    url = f"https://html.duckduckgo.com/html/?q={q}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": _UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            html = resp.read().decode("utf-8", "ignore").lower()
    except Exception:
        return None, "search-failed"
    game_hits = sum(html.count(t) for t in ("store.steampowered", "epicgames", "gaming",
                                           "game", "minecraft", "roblox", "steamcommunity"))
    prog_hits = sum(html.count(t) for t in ("download", "official site", "productivity",
                                           "software", "application", "microsoft"))
    if game_hits > prog_hits and game_hits >= 3:
        return "game", f"web:game({game_hits})"
    if prog_hits >= 3:
        return "program", f"web:program({prog_hits})"
    return None, f"web:inconclusive(g{game_hits}/p{prog_hits})"
