"""Windows metadata reads: PE version info, registry uninstall DB, appx lookup."""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import struct
import winreg
from functools import lru_cache

version = ctypes.windll.version
version.GetFileVersionInfoSizeW.argtypes = [wt.LPCWSTR, ctypes.POINTER(wt.DWORD)]
version.GetFileVersionInfoSizeW.restype = wt.DWORD
version.GetFileVersionInfoW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p]
version.GetFileVersionInfoW.restype = wt.BOOL
version.VerQueryValueW.argtypes = [
    ctypes.c_void_p, wt.LPCWSTR, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(ctypes.c_uint)
]
version.VerQueryValueW.restype = wt.BOOL

_EMPTY_INFO = {"company": "", "desc": "", "product": "", "orig": ""}


def _query_str(data, trans_list: list[str], name: str) -> str:
    plen = ctypes.c_uint(0)
    pbuf = ctypes.c_void_p(0)
    for trans in trans_list:
        q = f"\\StringFileInfo\\{trans}\\{name}"
        if version.VerQueryValueW(data, q, ctypes.byref(pbuf), ctypes.byref(plen)):
            if pbuf.value and plen.value > 0:
                return ctypes.wstring_at(pbuf.value, plen.value - 1).strip()
    return ""


def file_version_info(exe: str) -> dict:
    if not exe:
        return dict(_EMPTY_INFO)
    try:
        dummy = wt.DWORD(0)
        size = version.GetFileVersionInfoSizeW(exe, ctypes.byref(dummy))
        if not size:
            return dict(_EMPTY_INFO)
        data = ctypes.create_string_buffer(size)
        if not version.GetFileVersionInfoW(exe, 0, size, data):
            return dict(_EMPTY_INFO)
        plen = ctypes.c_uint(0)
        pbuf = ctypes.c_void_p(0)
        trans_list: list[str] = []
        if version.VerQueryValueW(data, "\\VarFileInfo\\Translation",
                                  ctypes.byref(pbuf), ctypes.byref(plen)):
            if pbuf.value and plen.value >= 4:
                raw = ctypes.string_at(pbuf.value, plen.value)
                for off in range(0, len(raw) - 3, 4):
                    lang, cp = struct.unpack_from("<HH", raw, off)
                    code = f"{lang:04x}{cp:04x}"
                    if code not in trans_list:
                        trans_list.append(code)
        for fallback in ("040904b0", "040904e4", "000004b0"):
            if fallback not in trans_list:
                trans_list.append(fallback)
        return {
            "company": _query_str(data, trans_list, "CompanyName"),
            "desc": _query_str(data, trans_list, "FileDescription"),
            "product": _query_str(data, trans_list, "ProductName"),
            "orig": _query_str(data, trans_list, "OriginalFilename"),
        }
    except OSError:
        return dict(_EMPTY_INFO)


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


_BOUNDARY = set(" -_()[]/.:·")


def _prefix_boundary(full: str, prefix: str) -> bool:
    if len(prefix) < 3 or not full.startswith(prefix):
        return False
    if len(full) == len(prefix):
        return True
    return full[len(prefix)] in _BOUNDARY


def registry_match(display_name: str) -> dict:
    db = uninstall_db()
    n = display_name.strip().lower()
    if not n:
        return {}
    if n in db:
        return db[n]
    for key, rec in db.items():
        if key and (_prefix_boundary(key, n) or _prefix_boundary(n, key)):
            return rec
    return {}
