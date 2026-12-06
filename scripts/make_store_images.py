"""Store-listing marketing images v2: photo zone 860px + clean 220px brand band.
No scrim over content: title band can never collide with icons/window.
Run: python scripts/make_store_images.py   (needs shots/raw_*.png)
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S = Path(__file__).resolve().parent.parent / "shots"
W, H = 1920, 1080
BAND = 220
IMG_H = H - BAND
BG = (10, 14, 22)
ACCENT = (63, 140, 255)
ORANGE = (255, 140, 26)
CYAN = (46, 196, 214)
TEXT = (232, 238, 247)
MUTED = (158, 172, 196)


def font(size, bold=False):
    """Hangul-first stack; Malgun Gothic covers Latin/CJK/Cyrillic too."""
    names = (["malgunbd.ttf", "segoeuib.ttf"] if bold
             else ["malgun.ttf", "segoeui.ttf"])
    for n in names:
        p = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", n)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()

_FDIR = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
_SPC = {  # unicode range -> font file that has real glyphs (vision-verified)
    (0x0590, 0x05FF): "tahoma.ttf",    # hebrew
    (0x0600, 0x06FF): "tahoma.ttf",    # arabic
    (0x0E00, 0x0E7F): "tahoma.ttf",    # thai
    (0x0900, 0x097F): "Nirmala.ttc",   # devanagari
    (0x3400, 0x9FFF): "msyh.ttc",      # CJK ideographs (malgun misses 简)
    (0xF900, 0xFAFF): "msyh.ttc",
    (0x3000, 0x30FF): "msyh.ttc",      # kana
}
_fcache = {}


def _fontfor(ch, size, bold=False):
    fn = "malgunbd.ttf" if bold else "malgun.ttf"
    for (lo, hi), f2 in _SPC.items():
        if lo <= ord(ch) <= hi:
            fn = f2
            break
    path = os.path.join(_FDIR, fn)
    if not os.path.exists(path):
        path = os.path.join(_FDIR, "malgun.ttf")
    key = (path, size, bold)
    if key not in _fcache:
        _fcache[key] = ImageFont.truetype(path, size, index=0)
    return _fcache[key]


def draw_mixed(d, xy, text, size, fill, bold=False, shadow=True):
    """Script-aware run rendering (Malgun/Tahoma/Nirmala/MSYaHei)."""
    x, y = xy
    cur, curfont = "", None

    def flush(t_, fnt):
        nonlocal x
        if not t_:
            return
        if shadow:
            d.text((x + 2, y + 2), t_, font=fnt, fill=(0, 0, 0, 200))
        d.text((x, y), t_, font=fnt, fill=fill)
        x += d.textlength(t_, font=fnt)

    for ch in text:
        fnt = _fontfor(ch, size, bold)
        if curfont is not None and fnt is not curfont:
            flush(cur, curfont)
            cur = ""
        cur += ch
        curfont = fnt
    flush(cur, curfont)
    return x - xy[0]


def measure(d, text, size, bold=False):
    w = 0
    cur, curfont = "", None
    for ch in text:
        fnt = _fontfor(ch, size, bold)
        if curfont is not None and fnt is not curfont:
            w += d.textlength(cur, font=curfont)
            cur = ""
        cur += ch
        curfont = fnt
    if cur:
        w += d.textlength(cur, font=curfont)
    return w


def base_canvas():
    return Image.new("RGB", (W, H), BG)


def compose(raw, chips=(), title="", sub=""):
    im0 = Image.open(raw).convert("RGB").crop((0, 0, W, min(IMG_H, 1080)))
    canvas = base_canvas()
    canvas.paste(im0, (0, 0))
    d = ImageDraw.Draw(canvas, "RGBA")
    # separator glow line
    d.rectangle([0, IMG_H, W, IMG_H + 3], fill=ACCENT)
    # brand band
    fb = font(46, True)
    fs = font(28)
    draw_mixed(d, (70, IMG_H + 34), title, 46, TEXT, bold=True)
    draw_mixed(d, (72, IMG_H + 108), sub, 28, MUTED)
    mark = font(30, True)
    tw = d.textlength("IconNest", font=mark)
    bx = W - tw - 70 - 44
    d.rounded_rectangle([bx, IMG_H + 46, bx + tw + 44, IMG_H + 100], radius=13,
                        fill=ACCENT)
    d.ellipse([bx + 12, IMG_H + 58, bx + 32, IMG_H + 78], fill=(245, 243, 255))
    d.text((bx + 46, IMG_H + 52), "IconNest", font=mark, fill=(255, 255, 255))
    # chips in the photo zone
    fch = font(28, True)
    for (x, y, txt, color, arrow) in chips:
        t2 = measure(d, txt, 28)
        box = (x, y, x + t2 + 40, y + fch.size + 24)
        d.rounded_rectangle(box, radius=14, fill=(12, 16, 26, 236),
                            outline=color, width=3)
        draw_mixed(d, (x + 20, y + 10), txt, 28, TEXT, shadow=False)
        if arrow:
            ax, ay = arrow
            cx = (box[0] + box[2]) / 2
            cy = box[3] if ay > box[3] else box[1]
            d.line([cx, cy, ax, ay], fill=color, width=4)
            d.ellipse([ax - 8, ay - 8, ax + 8, ay + 8], fill=color)
    return canvas


def main():
    out = []
    if (S / "raw_01_desktop.png").exists():
        c = compose(S / "raw_01_desktop.png",
                    chips=[(1310, 250, "게임은 게임끼리", ORANGE, (1040, 300)),
                           (1310, 400, "앱은 앱끼리", ACCENT, (1060, 450)),
                           (1310, 550, "문서·폴더·압축은 하단", CYAN, (1060, 640))],
                    title="같은 종류끼리 자동 분류 · 배치",
                    sub="이름이 아니라 대상·버전·설치정보로 game / app / document를 가려냅니다")
        c.save(S / "store_01_desktop.png"); out.append("store_01")
    if (S / "raw_02_window.png").exists():
        c = compose(S / "raw_02_window.png",
                    chips=[(1300, 300, "근거까지 투명하게", CYAN, None),
                           (1300, 460, "웹검색 결과 표시", ORANGE, None)],
                    title="무엇인지 알려주는 아이콘 정리",
                    sub="분류·웹근거(⌕웹)·화면 배정·되돌리기, 한 창에서")
        c.save(S / "store_02_window.png"); out.append("store_02")
    if (S / "raw_03_assign_dialog.png").exists():
        bgp = S / "banner_raw.png" if (S / "banner_raw.png").exists() else S / "hero_raw.png"
        base = Image.open(bgp).convert("RGB")
        ch = base.width * 7 // 16
        top = max(0, (base.height - ch) // 2)
        base = base.crop((0, top, base.width, min(top + ch, base.height))) \
            .resize((W, IMG_H), Image.LANCZOS)
        canvas = base_canvas()
        canvas.paste(base, (0, 0))
        d = ImageDraw.Draw(canvas, "RGBA")
        dlg = Image.open(S / "raw_03_assign_dialog.png").convert("RGB")
        sc = 2.1
        ds = (int(dlg.width * sc), int(dlg.height * sc))
        dy = (IMG_H - ds[1]) // 2 - 10
        d.rounded_rectangle([158, dy + 10, 158 + ds[0] + 12, dy + ds[1] + 12],
                            16, fill=(0, 0, 0, 160))
        canvas.paste(dlg.resize(ds, Image.LANCZOS), (150, dy))
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rounded_rectangle([150, dy, 150 + ds[0], dy + ds[1]], 14,
                            outline=ACCENT, width=3)
        fb = font(46, True); fs = font(28); mark = font(30, True)
        d.rectangle([0, IMG_H, W, IMG_H + 3], fill=ACCENT)
        d.text((70, IMG_H + 34), "분류별 화면 배정", font=fb, fill=TEXT)
        d.text((72, IMG_H + 108), "각 카테고리가 어느 모니터에 놓일지 직접 지정",
               font=fs, fill=MUTED)
        tw = d.textlength("IconNest", font=mark)
        bx = W - tw - 114
        d.rounded_rectangle([bx, IMG_H + 46, bx + tw + 44, IMG_H + 100],
                            radius=13, fill=ACCENT)
        d.ellipse([bx + 12, IMG_H + 58, bx + 32, IMG_H + 78], fill=(245, 243, 255))
        d.text((bx + 46, IMG_H + 52), "IconNest", font=mark, fill=(255, 255, 255))
        chipx = 150 + ds[0] + 60
        for i, (t2, cc) in enumerate([("게임 → 2번 화면", ORANGE),
                                      ("문서 → 1번 화면", CYAN),
                                      ("나머지 → 자동 유지", ACCENT)]):
            y = dy + 30 + i * 110
            d2 = ImageDraw.Draw(canvas, "RGBA")
            tt = d2.textlength(t2, font=fch)
            d2.rounded_rectangle([chipx, y, chipx + tt + 40, y + fch.size + 24],
                                 radius=14, fill=(12, 16, 26, 236),
                                 outline=cc, width=3)
            d2.text((chipx + 20, y + 10), t2, font=fch, fill=TEXT)
        canvas.save(S / "store_03_assign.png"); out.append("store_03")
    if (S / "raw_05_window_en.png").exists():
        c = compose(S / "raw_05_window_en.png",
                    chips=[(600, 130, "English UI", ACCENT, None)],
                    title="즉시 전환, 33개 언어 UI",
                    sub="언어 콤보에서 바로 선택 — 스토어 전 지역 대응")
        c.save(S / "store_04_language.png"); out.append("store_04")
    if (S / "raw_06_langpicker.png").exists():
        im0 = Image.open(S / "raw_06_langpicker.png").convert("RGB")
        im0 = im0.resize((W, IMG_H), Image.LANCZOS)
        canvas = base_canvas(); canvas.paste(im0, (0, 0))
        d2 = ImageDraw.Draw(canvas, "RGBA")
        fb = font(46, True)
        d2.rectangle([0, IMG_H, W, IMG_H + 3], fill=ACCENT)
        draw_mixed(d2, (70, IMG_H + 34), "즉시 전환, 33개 언어 UI", 46, TEXT, bold=True)
        draw_mixed(d2, (72, IMG_H + 108),
                   "English · 한국어 · 日本語 · 简体中文 · العربية · हिन्दी · ไทย · Español",
                   28, MUTED)
        canvas.save(S / "store_05_languages.png"); out.append("store_05")

    if (S / "hero_raw.png").exists():
        im = Image.open(S / "hero_raw.png").convert("RGB")
        ch = im.width * 9 // 16
        top = (im.height - ch) // 2
        im = im.crop((0, top, im.width, top + ch)).resize((W, H), Image.LANCZOS)
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, H - 360, W, H], fill=(8, 11, 18, 185))
        ft = font(92, True)
        draw_mixed(d, (70, H - 322), "바탕화면,", 92, TEXT, bold=True)
        draw_mixed(d, (70, H - 202), "한 번에 정리", 92, TEXT, bold=True)
        d.rectangle([70, H - 92, 190, H - 86], fill=ACCENT)
        draw_mixed(d, (72, H - 76), "IconNest — 자동 분류 아이콘 오거나이저", 32, MUTED)
        mark = font(30, True)
        tw = d.textlength("IconNest", font=mark)
        d.rounded_rectangle([70, 60, 70 + tw + 74, 116], radius=14, fill=ACCENT)
        d.ellipse([86, 74, 106, 94], fill=(245, 243, 255))
        d.text((122, 70), "IconNest", font=mark, fill=(255, 255, 255))
        im.save(S / "hero.png"); out.append("hero")
    print("produced:", out)


fch = font(28, True)

if __name__ == "__main__":
    main()
