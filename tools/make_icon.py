"""Generate launcher icons (adaptive foreground + legacy PNGs) into res/."""
import math, os, sys
from PIL import Image, ImageDraw

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "res")
BG_TOP, BG_BOT = (255, 167, 38), (239, 108, 0)   # orange gradient
SUN, DIM = (255, 255, 255), (255, 255, 255, 90)
SS = 4  # supersampling

def sun(draw, cx, cy, r):
    """Sun: left half solid, right half translucent (brightness symbol)."""
    # rays
    for i in range(8):
        a = i * math.pi / 4
        x1, y1 = cx + math.cos(a) * r * 1.45, cy + math.sin(a) * r * 1.45
        x2, y2 = cx + math.cos(a) * r * 1.95, cy + math.sin(a) * r * 1.95
        draw.line([(x1, y1), (x2, y2)], fill=SUN, width=int(r * 0.32))
        for (x, y) in ((x1, y1), (x2, y2)):
            w = r * 0.16
            draw.ellipse([x - w, y - w, x + w, y + w], fill=SUN)
    # disc: full ring, then left half filled
    box = [cx - r, cy - r, cx + r, cy + r]
    draw.ellipse(box, fill=DIM, outline=SUN, width=int(r * 0.2))
    draw.pieslice(box, 90, 270, fill=SUN)

def gradient(size):
    g = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(g)
    for y in range(size):
        t = y / (size - 1)
        d.line([(0, y), (size, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))
    return g

def foreground(px):
    """108dp adaptive foreground; artwork kept inside the 66dp safe zone."""
    S = px * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sun(ImageDraw.Draw(layer), S / 2, S / 2, S * 0.135)
    im = Image.alpha_composite(im, layer)
    return im.resize((px, px), Image.LANCZOS)

def legacy(px, round_=False):
    """Pre-Android-8 icon: rounded square (or circle) with the sun."""
    S = px * SS
    mask = Image.new("L", (S, S), 0)
    m = ImageDraw.Draw(mask)
    inset = S * 0.04
    if round_:
        m.ellipse([inset, inset, S - inset, S - inset], fill=255)
    else:
        m.rounded_rectangle([inset, inset, S - inset, S - inset], radius=S * 0.22, fill=255)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    im.paste(gradient(S), (0, 0), mask)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sun(ImageDraw.Draw(layer), S / 2, S / 2, S * 0.17)
    im = Image.alpha_composite(im, layer)
    return im.resize((px, px), Image.LANCZOS)

DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for name, f in DENS.items():
    d = os.path.join(RES, f"mipmap-{name}")
    os.makedirs(d, exist_ok=True)
    legacy(int(48 * f)).save(os.path.join(d, "ic_launcher.png"))
    foreground(int(108 * f)).save(os.path.join(d, "ic_launcher_foreground.png"))

any26 = os.path.join(RES, "mipmap-anydpi-v26")
os.makedirs(any26, exist_ok=True)
xml = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
"""
for n in ("ic_launcher.xml",):
    open(os.path.join(any26, n), "w").write(xml)

dr = os.path.join(RES, "drawable")
os.makedirs(dr, exist_ok=True)
open(os.path.join(dr, "ic_launcher_background.xml"), "w").write("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <gradient android:angle="270" android:startColor="#FFA726" android:endColor="#EF6C00"/>
</shape>
""")

# preview for humans
prev = Image.new("RGBA", (192 * 3 + 40, 232), (245, 245, 245, 255))
prev.paste(legacy(192), (10, 20), legacy(192))
prev.paste(legacy(192, True), (202 + 10, 20), legacy(192, True))
ad = gradient(192); ad.alpha_composite(foreground(192)); msk = Image.new("L", (192, 192), 0)
ImageDraw.Draw(msk).ellipse([0, 0, 191, 191], fill=255)
prev.paste(ad, (394 + 20, 20), msk)
if len(sys.argv) > 1: prev.save(sys.argv[1])
print("icons written")
