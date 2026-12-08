"""Desktop icon access via the shell's SysListView32 (FolderView).

Reads and moves the real desktop icons without touching files:
  * enumerate item count + display names (cross-process memory)
  * get/set icon positions (LVM_SETITEMPOSITION32 via remote POINT)
  * toggle auto-arrange, set icon spacing

All coordinates are physical pixels; call enable_dpi_awareness() first.
"""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
from ctypes import byref, c_void_p, create_unicode_buffer, pointer, sizeof

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# ── messages ──────────────────────────────────────────────────────────────
LVM_FIRST = 0x1000
LVM_GETITEMCOUNT = LVM_FIRST + 4
LVM_GETITEMPOSITION = LVM_FIRST + 16
LVM_SETITEMPOSITION32 = LVM_FIRST + 49
LVM_GETITEMSPACING = LVM_FIRST + 51
LVM_SETICONSPACING = LVM_FIRST + 53
LVM_GETITEMTEXTW = LVM_FIRST + 115

LVS_AUTOARRANGE = 0x0100
GWL_STYLE = -16

PROCMEM = 0x0008 | 0x0010 | 0x0020 | 0x0040  # QUERY|VM_READ|VM_WRITE|OPERATE
MEM_COMMIT_RESERVE = 0x1000 | 0x2000
MEM_RELEASE = 0x8000

LRESULT = ctypes.c_ssize_t
SIZE_T = ctypes.c_size_t

SendMessageW = user32.SendMessageW
SendMessageW.argtypes = [c_void_p, wt.UINT, wt.WPARAM, wt.LPARAM]
SendMessageW.restype = LRESULT

SendMessageTimeoutW = user32.SendMessageTimeoutW
SendMessageTimeoutW.argtypes = [
    c_void_p, wt.UINT, wt.WPARAM, wt.LPARAM, wt.UINT, wt.UINT, ctypes.POINTER(LRESULT)
]
SendMessageTimeoutW.restype = LRESULT

FindWindowW = user32.FindWindowW
FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
FindWindowW.restype = c_void_p

FindWindowExW = user32.FindWindowExW
FindWindowExW.argtypes = [c_void_p, c_void_p, wt.LPCWSTR, wt.LPCWSTR]
FindWindowExW.restype = c_void_p

GetWindowThreadProcessId = user32.GetWindowThreadProcessId
GetWindowThreadProcessId.argtypes = [c_void_p, ctypes.POINTER(wt.DWORD)]
GetWindowThreadProcessId.restype = wt.DWORD

GetWindowLongW = user32.GetWindowLongW
GetWindowLongW.argtypes = [c_void_p, ctypes.c_int]
GetWindowLongW.restype = ctypes.c_long

SetWindowLongW = user32.SetWindowLongW
SetWindowLongW.argtypes = [c_void_p, ctypes.c_int, ctypes.c_long]
SetWindowLongW.restype = ctypes.c_long

GetWindowRect = user32.GetWindowRect
GetWindowRect.argtypes = [c_void_p, ctypes.POINTER(wt.RECT)]
GetWindowRect.restype = wt.BOOL

EnumWindows = user32.EnumWindows
EnumWindows.argtypes = [c_void_p, wt.LPARAM]
EnumWindows.restype = wt.BOOL

user32.SetProcessDpiAwarenessContext.argtypes = [c_void_p]
user32.SetProcessDpiAwarenessContext.restype = wt.BOOL

kernel32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
kernel32.OpenProcess.restype = c_void_p

kernel32.VirtualAllocEx.argtypes = [c_void_p, c_void_p, SIZE_T, wt.DWORD, wt.DWORD]
kernel32.VirtualAllocEx.restype = c_void_p

kernel32.VirtualFreeEx.argtypes = [c_void_p, c_void_p, SIZE_T, wt.DWORD]
kernel32.VirtualFreeEx.restype = wt.BOOL

kernel32.WriteProcessMemory.argtypes = [
    c_void_p, c_void_p, c_void_p, SIZE_T, ctypes.POINTER(SIZE_T)
]
kernel32.WriteProcessMemory.restype = wt.BOOL

kernel32.ReadProcessMemory.argtypes = [
    c_void_p, c_void_p, c_void_p, SIZE_T, ctypes.POINTER(SIZE_T)
]
kernel32.ReadProcessMemory.restype = wt.BOOL

kernel32.CloseHandle.argtypes = [c_void_p]
kernel32.CloseHandle.restype = wt.BOOL


def enable_dpi_awareness() -> None:
    """Per-monitor-v2: otherwise every coordinate lies on scaled displays."""
    try:
        user32.SetProcessDpiAwarenessContext(c_void_p(-4))
    except OSError:
        pass


class LVITEMW(ctypes.Structure):
    _fields_ = [
        ("mask", ctypes.c_uint),
        ("iItem", ctypes.c_int),
        ("iSubItem", ctypes.c_uint),
        ("state", ctypes.c_uint),
        ("stateMask", ctypes.c_uint),
        ("pszText", c_void_p),
        ("cchTextMax", ctypes.c_int),
        ("iImage", ctypes.c_int),
        ("lParam", c_void_p),
        ("iIndent", ctypes.c_int),
        ("iGroupId", ctypes.c_int),
        ("cchText", ctypes.c_uint),
        ("pvData", c_void_p),
    ]


def _hint(h) -> int:
    return (ctypes.cast(h, c_void_p).value or 0) if not isinstance(h, int) else h


def _find_defview_in_children(parent: int) -> int | None:
    child = FindWindowExW(c_void_p(parent), None, "SHELLDLL_DefView", None)
    if child:
        return _hint(child)
    # Windows 11 24H2+ can host WorkerW as a child of Progman
    worker = FindWindowExW(c_void_p(parent), None, "WorkerW", None)
    while worker:
        dv = FindWindowExW(c_void_p(worker), None, "SHELLDLL_DefView", None)
        if dv:
            return _hint(dv)
        worker = FindWindowExW(c_void_p(parent), c_void_p(worker), "WorkerW", None)
    return None


def _find_workerw_defview() -> int | None:
    prog = _hint(FindWindowW("Progman", None))
    if prog:
        dv = _find_defview_in_children(prog)
        if dv:
            return dv
    for w in _enum_windows():
        child = FindWindowExW(c_void_p(w), None, "SHELLDLL_DefView", None)
        if child:
            return _hint(child)
    # Last resort: undocumented poke to ensure WorkerW/DefView exists
    if prog:
        res = LRESULT(0)
        SendMessageTimeoutW(
            c_void_p(prog), 0x052C, wt.WPARAM(0), wt.LPARAM(0), 0, 100, byref(res)
        )
        dv = _find_defview_in_children(prog)
        if dv:
            return dv
        for w in _enum_windows():
            child = FindWindowExW(c_void_p(w), None, "SHELLDLL_DefView", None)
            if child:
                return _hint(child)
    return None


def _enum_windows() -> list[int]:
    out: list[int] = []

    @ctypes.WINFUNCTYPE(wt.BOOL, c_void_p, wt.LPARAM)
    def _cb(hwnd, _l):
        out.append(_hint(hwnd))
        return True

    EnumWindows(ctypes.cast(_cb, c_void_p), 0)
    return out


def desktop_listview() -> int:
    """HWND of the desktop's SysListView32, or raise."""
    defview = _find_workerw_defview()
    if not defview:
        raise RuntimeError("SHELLDLL_DefView not found — is explorer running?")
    lv = FindWindowExW(c_void_p(defview), None, "SysListView32", "FolderView")
    if not lv:
        lv = FindWindowExW(c_void_p(defview), None, "SysListView32", None)
    if not lv:
        raise RuntimeError("FolderView SysListView32 not found")
    return _hint(lv)


class DesktopIcons:
    """Item access for the live desktop view."""

    TEXT_BUF_CHARS = 512

    def __init__(self):
        self.hwnd = desktop_listview()
        pid = wt.DWORD(0)
        GetWindowThreadProcessId(c_void_p(self.hwnd), byref(pid))
        self.pid = pid.value
        self.proc = kernel32.OpenProcess(PROCMEM, False, self.pid)
        if not self.proc:
            raise ctypes.WinError()
        self._rstruct = None
        self._rpoint = None
        self._rtext = None
        try:
            # one reusable remote block: LVITEMW + POINT + text buffer
            self._rstruct = kernel32.VirtualAllocEx(
                self.proc, None, sizeof(LVITEMW), MEM_COMMIT_RESERVE, 0x04
            )
            self._rpoint = kernel32.VirtualAllocEx(
                self.proc, None, sizeof(wt.POINT), MEM_COMMIT_RESERVE, 0x04
            )
            self._rtext = kernel32.VirtualAllocEx(
                self.proc, None, self.TEXT_BUF_CHARS * 2, MEM_COMMIT_RESERVE, 0x04
            )
            if not (self._rstruct and self._rpoint and self._rtext):
                raise RuntimeError("VirtualAllocEx failed")
        except Exception:
            self.close()
            raise

    def __enter__(self) -> DesktopIcons:
        return self

    def __exit__(self, *_exc) -> None:
        self.close()

    # ── basics ────────────────────────────────────────────────────────────
    def count(self) -> int:
        return SendMessageW(c_void_p(self.hwnd), LVM_GETITEMCOUNT, 0, 0)

    def name(self, index: int) -> str:
        item = LVITEMW()
        item.mask = 0x0001  # LVIF_TEXT
        item.iItem = index
        item.iSubItem = 0
        item.pszText = self._rtext
        item.cchTextMax = self.TEXT_BUF_CHARS
        if not kernel32.WriteProcessMemory(
            self.proc, self._rstruct, byref(item), sizeof(item), None
        ):
            raise ctypes.WinError()
        got = SendMessageW(c_void_p(self.hwnd), LVM_GETITEMTEXTW, index, self._rstruct)
        if got < 0:
            got = 0
        buf = (wt.WCHAR * (got + 1))()
        rd = ctypes.c_size_t(0)
        kernel32.ReadProcessMemory(self.proc, self._rtext, buf, (got + 1) * 2, byref(rd))
        return "".join(buf[:got])

    def names(self) -> list[str]:
        return [self.name(i) for i in range(self.count())]

    # ── geometry ──────────────────────────────────────────────────────────
    def position(self, index: int) -> tuple[int, int]:
        pt = wt.POINT(0, 0)
        if not kernel32.WriteProcessMemory(
            self.proc, self._rpoint, byref(pt), 8, None
        ):
            raise ctypes.WinError()
        SendMessageW(c_void_p(self.hwnd), LVM_GETITEMPOSITION, index, self._rpoint)
        rd = ctypes.c_size_t(0)
        kernel32.ReadProcessMemory(self.proc, self._rpoint, byref(pt), 8, byref(rd))
        return pt.x, pt.y

    def positions(self) -> list[tuple[int, int]]:
        return [self.position(i) for i in range(self.count())]

    def set_position(self, index: int, x: int, y: int) -> None:
        pt = wt.POINT(int(x), int(y))
        if not kernel32.WriteProcessMemory(
            self.proc, self._rpoint, byref(pt), 8, None
        ):
            raise ctypes.WinError()
        SendMessageW(c_void_p(self.hwnd), LVM_SETITEMPOSITION32, index, self._rpoint)

    def get_spacing(self) -> tuple[int, int]:
        """Current icon cell size (cx, cy) in physical px."""
        res = SendMessageW(c_void_p(self.hwnd), LVM_GETITEMSPACING, 0, 0)
        return int(res & 0xFFFF), int((res >> 16) & 0xFFFF)

    def set_spacing(self, cx: int, cy: int) -> None:
        """Icon cell size in physical px (LVM_SETICONSPACING wants MAKELONG)."""
        lparam = ((int(cy) & 0xFFFF) << 16) | (int(cx) & 0xFFFF)
        SendMessageW(c_void_p(self.hwnd), LVM_SETICONSPACING, 0, lparam)

    def window_origin(self) -> tuple[int, int]:
        """Screen coords of the ListView client origin — item coords are
        client-relative, monitor rects are screen-absolute."""
        r = wt.RECT()
        GetWindowRect(c_void_p(self.hwnd), byref(r))
        return r.left, r.top

    # ── style ─────────────────────────────────────────────────────────────
    def auto_arrange(self) -> bool:
        return bool(GetWindowLongW(c_void_p(self.hwnd), GWL_STYLE) & LVS_AUTOARRANGE)

    def set_auto_arrange(self, enabled: bool) -> None:
        style = GetWindowLongW(c_void_p(self.hwnd), GWL_STYLE)
        if enabled:
            style |= LVS_AUTOARRANGE
        else:
            style &= ~LVS_AUTOARRANGE
        SetWindowLongW(c_void_p(self.hwnd), GWL_STYLE, style)

    def close(self):
        proc = getattr(self, "proc", None)
        if not proc:
            return
        for attr in ("_rstruct", "_rpoint", "_rtext"):
            addr = getattr(self, attr, None)
            if addr:
                kernel32.VirtualFreeEx(proc, addr, 0, MEM_RELEASE)
                setattr(self, attr, None)
        kernel32.CloseHandle(proc)
        self.proc = None
