"""Reel 12: Launch "Jetzt auch fuers iPhone" – Keynote-Stil auf der Buehne."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS
import reel5
from reel5 import phone

DUR = 20.0
OUT = "./frames12en"

BG = velvet(W, H, seed=21, dark=0.45, spot=True).convert("RGB")


def spot_bg(t):
    # sanft atmendes Buehnenlicht
    im = BG.copy()
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = int(60 + 30 * math.sin(t * 1.3))
    ImageDraw.Draw(glow).ellipse([140, 300, 940, 1500], fill=(255, 200, 140, a))
    glow = glow.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(40)).resize((W, H))
    im = im.convert("RGBA")
    im.alpha_composite(glow)
    return im


L1 = text_layer("Theatre fans,", serif(112, 800), 820)
L2 = text_layer("have you ever forgotten\nwho was on stage that night?", serif_i(76, 500), 900, gold=False)
L3 = text_layer("Never again.", serif(190, 900), 900)
L4a = text_layer("MyCastLith", serif(150, 900), 800)
L4c = text_layer("your musical theatre diary", serif_i(60, 500), 960, gold=False)
L4b = text_layer("Every night.\nEvery cast.\nEvery seat.", sans(54, 800), 1220, gold=True, maxw=900)
L5b = text_layer("theatre nights", serif(90, 800), 1000)
L5c = text_layer("already logged by our fans", serif_i(52, 500), 1120, gold=False, maxw=900)
L6a = text_layer("Every curtain call deserves a home.", serif_i(60, 500), 1070, gold=False, maxw=900)
PH = phone("./shots/profil.jpg")


def num_layer(n):
    return text_layer(f"{n:,}", serif(230, 900), 800)


def end_layers(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im = Image.new("RGB", (W, H), (0, 0, 0))
    logo(im, 690, 120, sub=False)
    m = im.convert("L").point(lambda v: 255 if v > 8 else 0)
    lay.paste(im.convert("RGBA"), (0, 0), m)
    return lay


END_LOGO = end_layers(0)


def pill_layer(txt, cy, f):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tw = d.textlength(txt, font=f)
    x0, x1 = (W - tw) / 2 - 60, (W + tw) / 2 + 60
    g = gold_fill(int(x1 - x0), 116, vertical=False).convert("RGBA")
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, g.size[0] - 1, 115], radius=58, fill=255)
    lay.paste(g, (int(x0), cy - 58), m)
    d.text(((W - tw) / 2, cy - 32), txt, font=f, fill=(30, 10, 14))
    return lay


PILL = pill_layer("Now in the UK & US", 1250, sans(46, 800))
SMALL2 = text_layer("Link in bio", sans(40, 700), 1450, gold=True)
SMALL = text_layer("Free on the App Store & Google Play", sans(40, 700), 1380, gold=False)


def frame_at(t):
    im = spot_bg(t)
    im.alpha_composite(with_alpha(L1, fade(t, -1, 2.3, fi=0.01, fo=0.45)))
    im.alpha_composite(with_alpha(L2, fade(t, 2.2, 4.4, fi=0.45, fo=0.45)))
    # "Never again." mit Zoom + Funkeln
    if 4.3 < t < 6.9:
        a = fade(t, 4.4, 6.8, fi=0.3, fo=0.5)
        s = 1.25 - 0.25 * ease((t - 4.4) / 0.7)
        l3 = L3.resize((int(W * s), int(H * s)), Image.BILINEAR)
        ox, oy = (l3.size[0] - W) // 2, (l3.size[1] - H) // 2
        im.alpha_composite(with_alpha(l3.crop((ox, oy, ox + W, oy + H)), a))
        im.alpha_composite(with_alpha(sparkle_layer(t, 5), a))
    # Handy steigt auf
    if False:
        a = fade(t, 6.7, 12.0, fi=0.5, fo=0.5)
        p = ease((t - 6.7) / 1.0)
        pan = min(max((t - 8.0) / 3.5, 0), 1) * 0.35
        ph = phone("./shots/profil.jpg", pan) if pan > 0 else PH
        sc = 0.98
        ph = ph.resize((int(ph.size[0] * sc), int(ph.size[1] * sc)), Image.BILINEAR)
        x = (W - ph.size[0]) // 2
        y = int(370 + (1 - p) * 700)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([x + 20, y + 40, x + ph.size[0] + 20, y + ph.size[1] + 40], radius=70,
                                             fill=(0, 0, 0, 150))
        sh = sh.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10)).resize((W, H))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(sh)
        lay.alpha_composite(ph, (x, y))
        im.alpha_composite(with_alpha(lay, a))
        
        im.alpha_composite(with_alpha(L4b, fade(t, 7.8, 12.0, fi=0.4, fo=0.5)))
    if 6.6 < t < 12.2:
        im.alpha_composite(with_alpha(L4a, fade(t, 6.7, 12.0, fi=0.5, fo=0.5)))
        im.alpha_composite(with_alpha(L4c, fade(t, 7.3, 12.0, fi=0.5, fo=0.5)))
        im.alpha_composite(with_alpha(L4b, fade(t, 8.2, 12.0, fi=0.5, fo=0.5)))
        im.alpha_composite(with_alpha(sparkle_layer(t, 7), fade(t, 6.7, 12.0, fi=0.6, fo=0.5)))
    # Zahl zaehlt hoch
    if 11.8 < t < 15.6:
        a = fade(t, 12.0, 15.4, fi=0.4, fo=0.5)
        n = int(2208 * ease((t - 12.2) / 1.6))
        im.alpha_composite(with_alpha(num_layer(n), a))
        im.alpha_composite(with_alpha(L5b, fade(t, 12.5, 15.4, fi=0.4, fo=0.5)))
        im.alpha_composite(with_alpha(L5c, fade(t, 13.0, 15.4, fi=0.4, fo=0.5)))
    # Ende
    if t > 15.2:
        im.alpha_composite(with_alpha(END_LOGO, fade(t, 15.3, 99, fi=0.6)))
        im.alpha_composite(with_alpha(L6a, fade(t, 15.9, 99, fi=0.5)))
        p = ease((t - 16.5) / 0.5)
        if p > 0:
            pl = PILL.copy()
            im.alpha_composite(with_alpha(pl, p))
        im.alpha_composite(with_alpha(SMALL, fade(t, 17.0, 99, fi=0.5)))
        im.alpha_composite(with_alpha(SMALL2, fade(t, 17.3, 99, fi=0.5)))
        im.alpha_composite(with_alpha(sparkle_layer(t, 9), fade(t, 15.5, 99, fi=0.8) * 0.8))
    return im.convert("RGB")


if __name__ == "__main__":
    ts = sys.argv[1:]
    if ts:
        for s in ts:
            frame_at(float(s)).save(f"./s12en_{s}.jpg", quality=88)
    else:
        os.makedirs(OUT, exist_ok=True)
        for k in range(int(DUR * FPS)):
            frame_at(k / FPS).save(f"{OUT}/f{k:04d}.jpg", quality=92)
