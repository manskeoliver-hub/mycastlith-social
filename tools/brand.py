"""MyCastLith Instagram-Designsystem: Samtrot, Gold, Bühne."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os as _os
D = _os.path.dirname(_os.path.abspath(__file__)) + "/"
PF = D + "PlayfairDisplay[wght].ttf"
PFI = D + "PlayfairDisplay-Italic[wght].ttf"
MS = D + "Montserrat.ttf"

GOLD_LIGHT = (247, 222, 150)
GOLD = (212, 168, 82)
GOLD_DARK = (150, 108, 40)
CREAM = (250, 240, 220)
WINE = (120, 12, 30)
INK = (18, 6, 10)


def font(path, size, weight=400):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def serif(size, w=700):
    return font(PF, size, w)


def serif_i(size, w=500):
    return font(PFI, size, w)


def sans(size, w=500):
    return font(MS, size, w)


# ---------- Hintergründe ----------
def velvet(w, h, seed=1, dark=0.0, spot=True):
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, w)[None, :]
    y = np.linspace(0, 1, h)[:, None]
    folds = np.zeros((1, w))
    for f, a, p in [(9, .5, rng.random()), (17, .3, rng.random()), (31, .2, rng.random())]:
        folds += a * (0.5 + 0.5 * np.sin(2 * math.pi * (x * f + p)))
    folds = folds / folds.max()
    shade = 0.35 + 0.65 * folds ** 1.6
    # leichte Wellen nach unten
    shade = shade * (0.85 + 0.15 * np.cos(y * 3.1))
    if spot:
        d = np.sqrt(((x - .5) * 1.1) ** 2 + ((y - .38) * 0.9) ** 2)
        light = np.clip(1.25 - d * 1.6, 0.35, 1.25)
    else:
        light = np.ones((h, w)) * 0.9
    vign = np.clip(1.15 - np.sqrt((x - .5) ** 2 + (y - .5) ** 2) * 1.1, 0.25, 1)
    v = shade * light * vign * (1 - dark)
    base = np.array([150, 14, 34], dtype=float)
    img = np.clip(v[..., None] * base[None, None, :] + v[..., None] ** 3 * np.array([60, 10, 20]), 0, 255)
    im = Image.fromarray(img.astype(np.uint8), "RGB")
    noise = Image.effect_noise((w, h), 14).convert("RGB")
    return Image.blend(im, noise, 0.035)


def stage_dark(w, h, seed=2):
    """Fast schwarz mit Samtrot-Glühen von unten."""
    x = np.linspace(0, 1, w)[None, :]
    y = np.linspace(0, 1, h)[:, None]
    glow = np.clip(1.0 - np.sqrt(((x - .5) * 1.2) ** 2 + ((y - 1.05) * 1.3) ** 2), 0, 1) ** 1.5
    top = np.clip(1.0 - np.sqrt(((x - .5) * 1.4) ** 2 + ((y - .1) * 1.8) ** 2), 0, 1) ** 2 * .35
    r = 16 + glow * 120 + top * 60
    g = 6 + glow * 10 + top * 45
    b = 10 + glow * 24 + top * 20
    img = np.stack([r * np.ones_like(x), g * np.ones_like(x), b * np.ones_like(x)], -1)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    noise = Image.effect_noise((w, h), 14).convert("RGB")
    return Image.blend(im, noise, 0.03)


def gold_fill(w, h, vertical=True):
    t = np.linspace(0, 1, h if vertical else w)
    stops = [(0, GOLD_LIGHT), (.35, (255, 236, 180)), (.55, GOLD), (.8, GOLD_DARK), (1, (230, 190, 110))]
    cols = np.zeros((len(t), 3))
    for i, tt in enumerate(t):
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= tt <= b:
                k = (tt - a) / (b - a)
                cols[i] = np.array(ca) * (1 - k) + np.array(cb) * k
                break
    if vertical:
        arr = np.repeat(cols[:, None, :], w, 1)
    else:
        arr = np.repeat(cols[None, :, :], h, 0)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


# ---------- Text ----------
def wrap(text, f, maxw, draw):
    out = []
    for para in text.split("\n"):
        words, line = para.split(" "), ""
        for wd in words:
            test = (line + " " + wd).strip()
            if draw.textlength(test, font=f) <= maxw or not line:
                line = test
            else:
                out.append(line)
                line = wd
        out.append(line)
    return out


def text_block(img, text, f, cy=None, top=None, maxw=900, color=CREAM, gold=False,
               spacing=1.18, shadow=True, align="center", x0=None):
    """Zentrierter, umbrochener Text. Gibt untere Kante zurück."""
    W, H = img.size
    d = ImageDraw.Draw(img)
    lines = wrap(text, f, maxw, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * spacing)
    total = lh * len(lines)
    y = top if top is not None else int(cy - total / 2)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    for ln in lines:
        tw = d.textlength(ln, font=f)
        x = (W - tw) / 2 if align == "center" else x0
        md.text((x, y), ln, font=f, fill=255)
        y += lh
    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(10))
        img.paste((0, 0, 0), (0, 6), sh.point(lambda v: int(v * .55)))
    if gold:
        img.paste(gold_fill(W, H), (0, 0), mask)
    else:
        img.paste(color, (0, 0), mask)
    return y


def spaced(img, text, f, cy, color=GOLD, tracking=8):
    """Kleine Versal-Zeile mit Sperrung, zentriert."""
    d = ImageDraw.Draw(img)
    W = img.size[0]
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (W - total) / 2
    asc, desc = f.getmetrics()
    y = cy - (asc + desc) / 2
    for c, cw in zip(text, widths):
        d.text((x, y), c, font=f, fill=color)
        x += cw + tracking


# ---------- Ornamente ----------
def ornament_line(img, cy, width=360, color=GOLD):
    d = ImageDraw.Draw(img)
    W = img.size[0]
    x0, x1 = (W - width) / 2, (W + width) / 2
    d.line([(x0, cy), (W / 2 - 22, cy)], fill=color, width=2)
    d.line([(W / 2 + 22, cy), (x1, cy)], fill=color, width=2)
    star(d, W / 2, cy, 11, color)


def star(d, cx, cy, r, color, points=4):
    pts = []
    for i in range(points * 2):
        a = math.pi / points * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)


def sparkles(img, n=26, seed=3, area=None, alpha=1.0):
    rng = random.Random(seed)
    W, H = img.size
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = area or (0, 0, W, H)
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = rng.choice([4, 6, 8, 11, 15])
        a = int(rng.uniform(120, 255) * alpha)
        star(d, x, y, r, GOLD_LIGHT + (a,))
    glow = layer.filter(ImageFilter.GaussianBlur(6))
    img.paste(glow, (0, 0), glow)
    img.paste(layer, (0, 0), layer)


def frame(img, inset=44, color=GOLD, width=2):
    d = ImageDraw.Draw(img)
    W, H = img.size
    d.rectangle([inset, inset, W - inset, H - inset], outline=color, width=width)
    d.rectangle([inset + 10, inset + 10, W - inset - 10, H - inset - 10], outline=GOLD_DARK, width=1)
    for cx, cy in [(inset, inset), (W - inset, inset), (inset, H - inset), (W - inset, H - inset)]:
        star(d, cx, cy, 14, color)


def logo(img, cy, size=40, sub=True):
    f = serif(size, 700)
    spaced(img, "MyCastLith", f, cy, color=GOLD_LIGHT, tracking=2)
    if sub:
        spaced(img, "DEIN MUSICAL-TAGEBUCH", sans(int(size * .42), 600), cy + size * .95, color=GOLD, tracking=5)


def pill(img, text, cy, f=None, pad=(46, 20), fill=None, color=INK):
    f = f or sans(34, 700)
    d = ImageDraw.Draw(img)
    W = img.size[0]
    tw = d.textlength(text, font=f)
    asc, desc = f.getmetrics()
    h = asc + desc
    box = [(W - tw) / 2 - pad[0], cy - h / 2 - pad[1], (W + tw) / 2 + pad[0], cy + h / 2 + pad[1]]
    g = gold_fill(int(box[2] - box[0]), int(box[3] - box[1]))
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, g.size[0] - 1, g.size[1] - 1], radius=g.size[1] // 2, fill=255)
    img.paste(g, (int(box[0]), int(box[1])), m)
    d.text(((W - tw) / 2, cy - h / 2), text, font=f, fill=color)


def flag(d, x, y, s, color=(220, 40, 50)):
    d.line([(x, y), (x, y + s)], fill=CREAM, width=max(3, s // 14))
    d.polygon([(x, y), (x + s * .75, y + s * .18), (x, y + s * .38)], fill=color)


# ---------- Ausweis ----------
def badge(w=760, h=470, number="Nr. 0001"):
    """Goldener Original-Cast-Ausweis (RGBA)."""
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = stage_dark(w, h).convert("RGBA")
    # leicht rötlich
    tint = Image.new("RGBA", (w, h), (90, 8, 22, 120))
    base = Image.alpha_composite(base, tint)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=36, fill=255)
    card.paste(base, (0, 0), m)
    # goldener Rand
    ring = Image.new("L", (w, h), 0)
    rd = ImageDraw.Draw(ring)
    rd.rounded_rectangle([0, 0, w - 1, h - 1], radius=36, outline=255, width=10)
    rd.rounded_rectangle([22, 22, w - 23, h - 23], radius=24, outline=255, width=2)
    card.paste(gold_fill(w, h, vertical=False).convert("RGBA"), (0, 0), ring)
    d = ImageDraw.Draw(card)
    # Glanz
    shine = Image.new("L", (w, h), 0)
    ImageDraw.Draw(shine).polygon([(w * .55, 0), (w * .72, 0), (w * .42, h), (w * .25, h)], fill=38)
    card.paste((255, 240, 200), (0, 0), Image.composite(shine, Image.new("L", (w, h), 0), m))
    # Inhalt
    tmp = Image.new("RGB", (w, h))
    spaced_card = lambda t, f, cy, col, tr: _spaced_on(card, t, f, cy, col, tr)
    _spaced_on(card, "MyCastLith", serif(44, 700), 84, GOLD_LIGHT, 2)
    _spaced_on(card, "MITGLIEDSAUSWEIS", sans(18, 600), 128, GOLD, 7)
    # Titel gold
    tm = Image.new("L", (w, h), 0)
    f = serif(76, 800)
    tw = ImageDraw.Draw(tm).textlength("ORIGINAL CAST", font=f)
    ImageDraw.Draw(tm).text(((w - tw) / 2, 178), "ORIGINAL CAST", font=f, fill=255)
    card.paste(gold_fill(w, h).convert("RGBA"), (0, 0), tm)
    star(d, w / 2, 312, 16, GOLD_LIGHT)
    d.line([(w / 2 - 190, 312), (w / 2 - 30, 312)], fill=GOLD, width=2)
    d.line([(w / 2 + 30, 312), (w / 2 + 190, 312)], fill=GOLD, width=2)
    _spaced_on(card, "GRÜNDUNGSMITGLIED · VOR DEM VORHANG", sans(19, 600), 360, CREAM, 3)
    _spaced_on(card, number, serif_i(26, 500), 405, GOLD_LIGHT, 1)
    return card


def _spaced_on(img, text, f, cy, color, tracking):
    d = ImageDraw.Draw(img)
    W = img.size[0]
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = (W - total) / 2
    asc, desc = f.getmetrics()
    y = cy - (asc + desc) / 2
    for c, cw in zip(text, widths):
        d.text((x, y), c, font=f, fill=color)
        x += cw + tracking


def paste_shadowed(img, layer, pos, blur=30, opacity=170, offset=(0, 24)):
    a = layer.split()[-1]
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * opacity / 255)))
    pad = blur * 3
    big = Image.new("RGBA", (layer.size[0] + pad * 2, layer.size[1] + pad * 2), (0, 0, 0, 0))
    big.paste(sh, (pad, pad), sh)
    big = big.filter(ImageFilter.GaussianBlur(blur))
    img.paste(big, (pos[0] - pad + offset[0], pos[1] - pad + offset[1]), big)
    img.paste(layer, pos, layer)


def ticket(w=640, h=300, title="DEINE ERSTE SHOW", sub="Reihe ?  ·  Platz ?  ·  Datum ?"):
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    m = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=255)
    for cy in (0, h):
        md.ellipse([w * .72 - 26, cy - 26, w * .72 + 26, cy + 26], fill=0)
    paper = Image.new("RGBA", (w, h), (246, 233, 205, 255))
    noise = Image.effect_noise((w, h), 20).convert("RGBA")
    paper = Image.blend(paper, noise, .06)
    t.paste(paper, (0, 0), m)
    d = ImageDraw.Draw(t)
    for yy in range(30, h - 20, 22):
        d.line([(w * .72, yy), (w * .72, yy + 10)], fill=(150, 110, 60), width=3)
    d.rectangle([28, 28, w * .72 - 28, 74], fill=WINE)
    _spaced_on_box(t, "TICKET · PARKETT", sans(20, 700), (28, 28, w * .72 - 28, 74), CREAM, 5)
    _spaced_on_box(t, title, serif(35, 800), (28, 95, w * .72 - 28, 170), WINE, 1)
    _spaced_on_box(t, sub, sans(20, 600), (28, 180, w * .72 - 28, 220), (110, 70, 40), 1)
    _spaced_on_box(t, "EINLASS", sans(18, 700), (w * .72, 100, w, 140), WINE, 3)
    _spaced_on_box(t, "?", serif(90, 800), (w * .72, 140, w, 260), WINE, 0)
    return t.rotate(-6, resample=Image.BICUBIC, expand=True)


def _spaced_on_box(img, text, f, box, color, tracking):
    d = ImageDraw.Draw(img)
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = box[0] + (box[2] - box[0] - total) / 2
    asc, desc = f.getmetrics()
    y = box[1] + (box[3] - box[1] - (asc + desc)) / 2
    for c, cw in zip(text, widths):
        d.text((x, y), c, font=f, fill=color)
        x += cw + tracking
