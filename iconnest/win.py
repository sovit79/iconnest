"""Windows metadata reads: PE version info, registry uninstall DB, appx lookup."""
from __future__ import annotations

import ctypes
import winreg
from functools import lru_cache

version = ctypes.windll.version

VS_VERSION_INFO = "VS_FIXEDFILEINFO"
_lang = "\x00\x00"  # neutral: query translations[0] then fall back


def _ver_query(exe: str, name: str) -> str:
    size = version.GetFileVersionInfoSizeW(exe, None)
    if not size:
        return ""
    data = ctypes.create_string_buffer(size)
    if not version.GetFileVersionInfoW(exe, 0, size, data):
        return ""
    plen = ctypes.c_uint(0)
    pbuf = ctypes.c_void_p(0)
    for block in (f"\\VarFileInfo\\Translation",):
        if version.VerQueryValueW(data, block, ctypes.byref(pbuf), ctypes.byref(plen)):
            raw = ctypes.string_at(pbuf.value, 4)
            trans = f"{raw[0]:02x}{raw[1]:02x}{raw[2]:02x}{raw[3]:02x}"
            break
    else:
        trans = "040904b0"
    q = f"\\StringFileInfo\\{trans}\\{name}"
    if not version.VerQueryValueW(data, q, ctypes.byref(pbuf), ctypes.byref(plen)):
        q = f"\\StringFileInfo\\040904b0\\{name}"
        if not version.VerQueryValueW(data, q, ctypes.byref(pbuf), ctypes.byref(plen)):
            return ""
    return ctypes.wstring_at(pbuf.value, plen.value - 1).strip()


def file_version_info(exe: str) -> dict:
    if not exe:
        return {"company": "", "desc": "", "product": "", "orig": ""}
    try:
        return {
            "company": _ver_query(exe, "CompanyName"),
            "desc": _ver_query(exe, "FileDescription"),
            "product": _ver_query(exe, "ProductName"),
            "orig": _ver_query(exe, "OriginalFilename"),
        }
    except OSError:
        return {"company": "", "desc": "", "product": "", "orig": ""}


@lru_cache(maxsize=1)
def uninstall_db() -> dict[str, dict]:
    """lower(display-name) -> {publisher, install} across HKLM/HKCU(+Wow6432Node)."""
    db: dict[str, dict] = {}
    roots = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    for hive, path in roots:
        try:
            key = winreg.OpenKey(hive, path)
        except OSError:
            continue
        with key:
            for i in range(winreg.QueryInfoKey(key)[0]):
                try:
                    sub = winreg.OpenKey(key, winreg.EnumKey(key, i))
                except OSError:
                    continue
                with sub:
                    try:
                        name, _ = winreg.QueryValueEx(sub, "DisplayName")
                    except OSError:
                        continue
                    rec = {}
                    for field, val in (("Publisher", "publisher"), ("InstallLocation", "install"),
                                       ("DisplayIcon", "icon")):
                        try:
                            rec[val] = str(winreg.QueryValueEx(sub, field)[0])
                        except OSError:
                            rec[val] = ""
                    db.setdefault(str(name).strip().lower(), rec)
    return db


def registry_match(display_name: str) -> dict:
    db = uninstall_db()
    n = display_name.strip().lower()
    if n in db:
        return db[n]
    for key, rec in db.items():
        if key and (key.startswith(n) or n.startswith(key)):
            return rec
    return {}
