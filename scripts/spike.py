import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from iconnest.desk import DesktopIcons, enable_dpi_awareness
import ctypes

enable_dpi_awareness()
d = DesktopIcons()
n = d.count()
print("items:", n, "auto_arrange:", d.auto_arrange(), "hwnd:", hex(d.hwnd))
names = d.names()
for i, nm in enumerate(names):
    print(f"  [{i}] {nm!r} pos={d.position(i)}")

if n:
    d.set_auto_arrange(False)
    print("auto_arrange now:", d.auto_arrange())
    # grid: 6 cols, spacing 110x105 at 100% scale -> use GetDpiForWindow
    user32 = ctypes.windll.user32
    dpi = user32.GetDpiForWindow(ctypes.c_void_p(d.hwnd)) or 96
    s = dpi / 96.0
    cx, cy = int(120 * s), int(112 * s)
    d.set_spacing(cx, cy)
    x0, y0 = int(16 * s), int(16 * s)
    for i in range(n):
        col, row = i % 6, i // 6
        d.set_position(i, x0 + col * cx, y0 + row * cy)
    time.sleep(0.6)
    print("--- after grid ---")
    for i, nm in enumerate(names):
        print(f"  [{i}] {nm!r} pos={d.position(i)}")
