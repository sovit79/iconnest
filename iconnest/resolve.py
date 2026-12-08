"""Map desktop ListView names -> real files, and resolve what they point at."""
from __future__ import annotations

from contextlib import contextmanager
import ctypes
import os
from ctypes import byref, create_unicode_buffer, wintypes
from pathlib import Path

from . import win  # PE version info + registry helpers

CSIDL_DESKTOPDIRECTORY = 0x00
CSIDL_COMMON_DESKTOPDIRECTORY = 0x19


def desktop_dirs() -> list[Path]:
    shell32 = ctypes.windll.shell32
    out = []
    for csidl in (CSIDL_DESKTOPDIRECTORY, CSIDL_COMMON_DESKTOPDIRECTORY):
        buf = create_unicode_buffer(wintypes.MAX_PATH)
        if shell32.SHGetFolderPathW(None, csidl, None, 0, buf) == 0:
            p = Path(buf.value)
            if p.is_dir() and p not in out:
                out.append(p)
    return out


def list_files() -> dict[str, list[Path]]:
    """display-name (no ext) -> candidate file paths, across both desktop dirs."""
    table: dict[str, list[Path]] = {}
    for d in desktop_dirs():
        try:
            entries = sorted(d.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue
        for p in entries:
            if p.is_dir():
                key = p.name
            else:
                key = p.stem
            table.setdefault(key.lower(), []).append(p)
            table.setdefault(p.name.lower(), []).append(p)
    return table


def match_exists(view_name: str, table: dict) -> bool:
    """True if a display name corresponds to a real desktop file (any)."""
    return bool(table.get(view_name.lower()) or table.get(Path(view_name).stem.lower()))


def match_path(view_name: str, table: dict, used: set[Path]) -> Path | None:
    """Resolve a ListView display name to a file, preferring unused candidates."""
    for key in (view_name, Path(view_name).stem):
        for cand in table.get(key.lower(), []):
            if cand not in used:
                used.add(cand)
                return cand
    # names may carry a hidden extension difference
    for k, cands in table.items():
        if Path(k).stem.lower() == view_name.lower():
            for cand in cands:
                if cand not in used:
                    used.add(cand)
                    return cand
    return None


@contextmanager
def com_scope():
    """Initialize COM STA on the current thread (needed on worker threads)."""
    inited = False
    try:
        import pythoncom
        pythoncom.CoInitialize()
        inited = True
    except Exception:
        pass
    try:
        yield
    finally:
        if inited:
            try:
                import pythoncom
                pythoncom.CoUninitialize()
            except Exception:
                pass


def _url_target(path: Path) -> str:
    """Parse URL=... from a Windows .url / .website InternetShortcut file."""
    for enc in ("utf-8-sig", "mbcs", "latin-1"):
        try:
            text = path.read_text(encoding=enc)
            break
        except Exception:
            continue
    else:
        return ""
    in_section = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith((";", "#")):
            continue
        if line.startswith("[") and line.endswith("]"):
            in_section = line[1:-1].strip().lower() == "internetshortcut"
            continue
        if in_section or "=" in line:
            k, sep, v = line.partition("=")
            if sep and k.strip().lower() == "url":
                return v.strip()
    return ""


def shortcut_target(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in (".url", ".website"):
        return _url_target(path)
    if ext != ".lnk":
        return ""
    with com_scope():
        sh = None
        sc = None
        try:
            import win32com.client  # pywin32

            sh = win32com.client.Dispatch("WScript.Shell")
            sc = sh.CreateShortcut(str(path))
            return (sc.TargetPath or "").strip()
        except Exception:
            return ""
        finally:
            # Release COM wrappers BEFORE com_scope() calls CoUninitialize()
            sc = None
            sh = None
