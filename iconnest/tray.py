"""System tray + global hotkey + autostart for IconNest (pure ctypes).

Message-only window on its own thread: left click = quick arrange,
right click = native popup menu, Ctrl+Alt+I = quick arrange anywhere.
"""
from __future__ import annotations

import ctypes
import json
import threading
import time
from ctypes import byref, create_unicode_buffer, wintypes

from . import i18n, pipeline

user32 = ctypes.windll.user32
shell32 = ctypes.windll.shell32
kernel32 = ctypes.windll.kernel32

WM_TRAY = 0x0800
WM_APP_TASK = 0x8001
WM_APP_SHOW = 0x8002
WM_HOTKEY = 0x0312
WM_DESTROY = 0x0002
WM_NULL = 0x0000

LRESULT = ctypes.c_ssize_t

# precise prototypes: 64-bit handles/LPARAM overflow c_int defaults
user32.DefWindowProcW.restype = LRESULT
user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT,
                                  wintypes.WPARAM, wintypes.LPARAM]
user32.CreateWindowExW.restype = wintypes.HWND
user32.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR,
                                   wintypes.LPCWSTR, wintypes.DWORD,
                                   ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                   ctypes.c_int, wintypes.HWND, wintypes.HMENU,
                                   wintypes.HINSTANCE, wintypes.LPVOID]
kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
user32.RegisterClassExW.argtypes = [ctypes.c_void_p]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                wintypes.UINT]
user32.CreatePopupMenu.restype = wintypes.HMENU
user32.CreatePopupMenu.argtypes = []
user32.DestroyMenu.argtypes = [wintypes.HMENU]
user32.DestroyMenu.restype = wintypes.BOOL
user32.TrackPopupMenu.argtypes = [wintypes.HMENU, wintypes.UINT, ctypes.c_int,
                                  ctypes.c_int, ctypes.c_int, wintypes.HWND,
                                  ctypes.c_void_p]
user32.TrackPopupMenu.restype = wintypes.BOOL
user32.AppendMenuW.argtypes = [wintypes.HMENU, wintypes.UINT, ctypes.c_size_t,
                               wintypes.LPCWSTR]
user32.AppendMenuW.restype = wintypes.BOOL
user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
user32.GetCursorPos.restype = wintypes.BOOL
user32.GetSystemMetrics.restype = ctypes.c_int
user32.GetSystemMetrics.argtypes = [ctypes.c_int]
user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
user32.DestroyWindow.argtypes = [wintypes.HWND]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT,
                                wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int,
                                  wintypes.UINT, wintypes.UINT]
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.DestroyIcon.argtypes = [wintypes.HICON]
user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = ctypes.c_void_p
user32.ReleaseDC.argtypes = [wintypes.HWND, ctypes.c_void_p]
user32.ReleaseDC.restype = ctypes.c_int
user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND,
                                 wintypes.LPCWSTR, wintypes.LPCWSTR]
user32.FindWindowExW.restype = wintypes.HWND
shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.c_void_p]
shell32.Shell_NotifyIconW.restype = wintypes.BOOL

WM_LBUTTONUP = 0x0202
WM_RBUTTONUP = 0x0205
WM_RBUTTONDBLCLK = 0x0206
NIM_ADD, NIM_MODIFY, NIM_DELETE = 0, 1, 2
NIF_MESSAGE, NIF_ICON, NIF_TIP = 1, 2, 4
MF_CHECKED = 0x0008
MF_SEPARATOR = 0x0800
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
HKID = 0x4000  # hotkey id
HOTKEY = (MOD_ALT | MOD_CONTROL, ord("I"))  # CTRL + ALT + I
TRAY_CLASS = "IconNestTrayWindow"

MENU = ["scan", "groups", "grid", "column", "undo", "---",
        "open", "autostart", "---", "quit"]
MENU_KEYS = {"scan": "m_scan", "groups": "m_groups", "grid": "m_grid",
             "column": "m_column", "undo": "m_undo", "open": "m_open",
             "autostart": "m_autostart", "quit": "m_quit"}
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD), ("hWnd", ctypes.c_void_p),
        ("uID", wintypes.UINT), ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT), ("hIcon", ctypes.c_void_p),
        ("szTip", wintypes.WCHAR * 128), ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD), ("szInfo", wintypes.WCHAR * 256),
        ("uVersion", wintypes.UINT), ("szInfoTitle", wintypes.WCHAR * 64),
        ("dwInfoFlags", wintypes.DWORD), ("guidItem", ctypes.c_byte * 16),
        ("hIconBig", ctypes.c_void_p),
    ]


def make_icon(size: int = 32) -> int:
    """HICON of a rounded badge with a 2x2 nest grid (PIL + CreateIconIndirect)."""
    from PIL import Image, ImageDraw

    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle([1, 1, size - 2, size - 2], radius=max(3, size // 5),
                        fill=(124, 92, 255, 255))
    inset, gap = max(4, size // 5), max(2, size // 14)
    cell = (size - 2 * inset - gap) / 2
    light = (245, 243, 255, 240)
    for r in range(2):
        for c in range(2):
            x0, y0 = inset + c * (cell + gap), inset + r * (cell + gap)
            d.rounded_rectangle([x0, y0, x0 + cell, y0 + cell],
                                radius=max(1, size // 22), fill=light)
    return _hicon_from_image(image, size)


def _hicon_from_image(image, size: int) -> int:
    import ctypes.wintypes as wt
    rgba = image.convert("RGBA").tobytes("raw", "BGRA")

    class BIH(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", ctypes.c_long),
                    ("biHeight", ctypes.c_long), ("biPlanes", wt.WORD),
                    ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                    ("biSizeImage", wt.DWORD), ("biXPels", ctypes.c_long),
                    ("biYPels", ctypes.c_long), ("biClrUsed", wt.DWORD),
                    ("biClrImportant", wt.DWORD)]

    class ICONINFO(ctypes.Structure):
        _fields_ = [("fIcon", wt.BOOL), ("xHot", wt.DWORD), ("yHot", wt.DWORD),
                    ("hbmMask", wt.HBITMAP), ("hbmColor", wt.HBITMAP)]

    gdi32 = ctypes.windll.gdi32
    gdi32.CreateDIBSection.argtypes = [
        ctypes.c_void_p, ctypes.c_void_p, wt.UINT,
        ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p, wt.DWORD,
    ]
    gdi32.CreateDIBSection.restype = wt.HBITMAP
    gdi32.CreateBitmap.argtypes = [
        ctypes.c_int, ctypes.c_int, wt.UINT, wt.UINT, ctypes.c_void_p,
    ]
    gdi32.CreateBitmap.restype = wt.HBITMAP
    gdi32.DeleteObject.argtypes = [wt.HGDIOBJ]
    user32.CreateIconIndirect.argtypes = [ctypes.c_void_p]
    user32.CreateIconIndirect.restype = ctypes.c_void_p
    hdc = user32.GetDC(None)
    try:
        hdr = BIH(ctypes.sizeof(BIH), size, -size, 1, 32, 0, 0, 0, 0, 0, 0)
        bits = ctypes.c_void_p()
        hc = gdi32.CreateDIBSection(hdc, byref(hdr), 0, byref(bits), None, 0)
        if not hc or not bits:
            return 0
        row = size * 4
        for i in range(size):
            ctypes.memmove(bits.value + i * row, rgba[i * row:(i + 1) * row], row)
        stride = ((size + 31) // 32) * 4
        mask = bytearray(stride * size)
        for y in range(size):          # bottom-up
            src = size - 1 - y
            for x in range(size):
                if rgba[(src * size + x) * 4 + 3] == 0:
                    mask[y * stride + (x >> 3)] |= 0x80 >> (x & 7)
        hm = gdi32.CreateBitmap(size, size, 1, 1,
                                ctypes.cast(ctypes.create_string_buffer(bytes(mask)),
                                            ctypes.c_void_p))
        info = ICONINFO(1, 0, 0, hm, hc)
        hicon = user32.CreateIconIndirect(byref(info)) or 0
        gdi32.DeleteObject(hm)
        gdi32.DeleteObject(hc)
        return hicon
    finally:
        user32.ReleaseDC(None, hdc)


def is_msix_packaged() -> bool:
    """True when running inside a Windows MSIX / Store package container."""
    try:
        fn = kernel32.GetCurrentPackageFullName
        fn.argtypes = [ctypes.POINTER(wintypes.UINT), wintypes.LPWSTR]
        fn.restype = ctypes.c_long
        length = wintypes.UINT(0)
        rc = fn(byref(length), None)
        # APPMODEL_ERROR_NO_PACKAGE = 15700; ERROR_INSUFFICIENT_BUFFER = 122
        return rc == 122 or (rc == 0 and length.value > 0)
    except Exception:
        return False


def notify_existing_instance() -> bool:
    """Ask an already-running IconNest tray window to show its UI."""
    hwnd = user32.FindWindowExW(ctypes.c_void_p(-3), None, TRAY_CLASS, None)
    if hwnd:
        user32.PostMessageW(hwnd, WM_APP_SHOW, 0, 0)
        return True
    return False


def autostart_enabled() -> bool:
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, "IconNest")
        return True
    except OSError:
        return False


def autostart_set(enabled: bool, command: str) -> None:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0,
                        winreg.KEY_SET_VALUE) as k:
        if enabled:
            winreg.SetValueEx(k, "IconNest", 0, winreg.REG_SZ, command)
        else:
            try:
                winreg.DeleteValue(k, "IconNest")
            except OSError:
                pass


class Tray:
    """Tray presence; `on_action(name)` is called on the tray thread."""

    def __init__(self, on_action, tooltip=None):
        self.on_action = on_action
        self.tooltip = tooltip or i18n.t("traytip_default")
        self.autostart = autostart_enabled()
        self._tasks: list = []
        self._lock = threading.Lock()
        self._ready = threading.Event()
        self.hwnd = 0
        self.icon = 0
        self._proc = None

    def start(self, timeout=5.0) -> bool:
        self._thread = threading.Thread(target=self._bootstrap, daemon=True,
                                        name="IconNestTray")
        self._thread.start()
        return self._ready.wait(timeout) and bool(self.hwnd)

    # ── thread body ────────────────────────────────────────────────────────
    def _wnd(self, hwnd, msg, wparam, lparam):
        if msg == WM_TRAY:
            ev = lparam & 0xFFFF
            if ev == WM_LBUTTONUP:
                self._fire("groups")
            elif ev in (WM_RBUTTONUP, WM_RBUTTONDBLCLK):
                self._show_menu()
            return 0
        if msg == WM_HOTKEY:
            self._fire("groups")
            return 0
        if msg == WM_APP_SHOW:
            self._fire("open")
            return 0
        if msg == WM_APP_TASK:
            with self._lock:
                tasks, self._tasks = self._tasks, []
            for t in tasks:
                t()
            return 0
        if msg == WM_DESTROY:
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def _bootstrap(self):
        WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND,
                                     wintypes.UINT, wintypes.WPARAM,
                                     wintypes.LPARAM)
        self._proc = WNDPROC(self._wnd)
        user32.RegisterClassExW.restype = wintypes.USHORT

        class WNDCLASSEXW(ctypes.Structure):
            _fields_ = [("cbSize", wintypes.UINT), ("style", wintypes.UINT),
                        ("lpfnWndProc", ctypes.c_void_p),
                        ("cbClsExtra", ctypes.c_int),
                        ("cbWndExtra", ctypes.c_int),
                        ("hInstance", ctypes.c_void_p),
                        ("hIcon", ctypes.c_void_p),
                        ("hCursor", ctypes.c_void_p),
                        ("hbrBackground", ctypes.c_void_p),
                        ("lpszMenuName", wintypes.LPCWSTR),
                        ("lpszClassName", wintypes.LPCWSTR),
                        ("hIconSm", ctypes.c_void_p)]

        HWND_MESSAGE = ctypes.c_void_p(-3)
        wc = WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(wc)
        wc.lpfnWndProc = ctypes.cast(self._proc, ctypes.c_void_p)
        wc.hInstance = kernel32.GetModuleHandleW(None)
        wc.lpszClassName = TRAY_CLASS
        user32.RegisterClassExW(byref(wc))
        self.hwnd = user32.CreateWindowExW(
            0, wc.lpszClassName, "IconNest", 0, 0, 0, 0, 0,
            HWND_MESSAGE, None, wc.hInstance, None)
        self.icon = make_icon(user32.GetSystemMetrics(49) or 32)
        shell32.Shell_NotifyIconW(NIM_ADD, byref(self._data()))
        user32.RegisterHotKey(ctypes.c_void_p(self.hwnd), HKID, *HOTKEY)
        self._ready.set()

        msg = wintypes.MSG()
        while user32.GetMessageW(byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(byref(msg))
            user32.DispatchMessageW(byref(msg))
        # loop ended (WM_QUIT): tear down icon + hotkey
        shell32.Shell_NotifyIconW(NIM_DELETE, byref(self._data()))
        user32.UnregisterHotKey(ctypes.c_void_p(self.hwnd), HKID)
        if self.icon:
            user32.DestroyIcon(self.icon)
            self.icon = 0
        self.hwnd = 0

    def stop(self, timeout: float = 1.5):
        hwnd = self.hwnd
        if hwnd:
            user32.PostMessageW(ctypes.c_void_p(hwnd), 0x0010, 0, 0)  # WM_CLOSE
            th = getattr(self, "_thread", None)
            if th and th.is_alive() and th is not threading.current_thread():
                th.join(timeout=timeout)

    def post(self, fn):
        with self._lock:
            self._tasks.append(fn)
        if self.hwnd:
            user32.PostMessageW(ctypes.c_void_p(self.hwnd), WM_APP_TASK, 0, 0)

    def refresh_tip(self, text: str):
        self.tooltip = text
        self.post(lambda: shell32.Shell_NotifyIconW(NIM_MODIFY, byref(self._data())))

    def _data(self) -> NOTIFYICONDATAW:
        d = NOTIFYICONDATAW()
        d.cbSize = ctypes.sizeof(d)
        d.hWnd = ctypes.c_void_p(self.hwnd)
        d.uID = 1
        d.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        d.uCallbackMessage = WM_TRAY
        d.hIcon = ctypes.c_void_p(self.icon)
        d.szTip = self.tooltip[:127]
        return d

    def _fire(self, name):
        threading.Thread(target=lambda: self.on_action(name), daemon=True).start()

    def _show_menu(self):
        ids = {}
        menu = user32.CreatePopupMenu()
        for n, key in enumerate(MENU, start=1):
            if key == "---":
                user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
                continue
            flags = MF_CHECKED if key == "autostart" and self.autostart else 0
            user32.AppendMenuW(menu, flags, n, i18n.t(MENU_KEYS[key]))
            ids[n] = key
        pt = wintypes.POINT()
        user32.GetCursorPos(byref(pt))
        user32.SetForegroundWindow(ctypes.c_void_p(self.hwnd))
        choice = user32.TrackPopupMenu(menu, 0x0100 | 0x0002, pt.x, pt.y, 0,
                                       ctypes.c_void_p(self.hwnd), None)
        user32.PostMessageW(ctypes.c_void_p(self.hwnd), WM_NULL, 0, 0)
        user32.DestroyMenu(menu)
        if choice and int(choice) in ids:
            self._fire(ids[int(choice)])
