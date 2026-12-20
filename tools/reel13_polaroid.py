"""Reel 13: Polaroid-Wand (neuer Look) – warme Papierwand, Lichterkette, Polaroids werden angepinnt.
Thema: Emotion/Weihnachten „Das schönste Geschenk war ein Abend im Theater“.
Aufruf: python3 reel13_polaroid.py [zeiten...]  (ohne Zeiten: Video rendern)"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, star
from reelkit import W, H, ease, back, fade, ctext, render

INK = (46, 22, 26)
WINE = (128, 18, 40)
GOLD = (196, 150, 62)
CREAM = (250, 242, 228)

# ---------- Papierwand ----------
rng = np.random.default_rng(13)
y = np.linspace(0, 1, H)[:, None]
x = np.linspace(0, 1, W)[None, :]
base = np.array([244, 228, 202], float)
vig = np.clip(1.08 - np.sqrt((x - .5) ** 2 * 1.2 + (y - .45) ** 2) * .55, .82, 1.04)
paper = base[None, None, :] * vig[..., None]
grain = rng.normal(0, 5, (H // 4, W // 4))
grain = np.kron(grain, np.ones((4, 4)))[:H, :W]
paper = np.clip(paper + grain[..., None], 0, 255).astype(np.uint8)
WALL = Image.fromarray(paper, "RGB").filter(ImageFilter.GaussianBlur(1.2)).convert("RGBA")

# Lichterkette (Kurve oben, ausserhalb der Textzonen)
BULBS = []
for i in range(15):
    u = i / 14
    bx = -40 + u * (W + 80)
    by = 150 + 70 * math.sin(u * math.pi) + 10 * math.sin(u * 9)
    BULBS.append((bx, by, random.Random(i).uniform(0, 6.28)))


def lights(im, t):
    d = ImageDraw.Draw(im)
    pts = [(b[0], b[1] - 14) for b in BULBS]
    d.line(pts, fill=(90, 70, 50, 255), width=3)
    glow = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for bx, by, ph in BULBS:
        a = 0.55 + 0.45 * (math.sin(t * 2.2 + ph) + 1) / 2
        gd.ellipse([bx / 4 - 9, by / 4 - 9, bx / 4 + 9, by / 4 + 9], fill=(255, 196, 110, int(150 * a)))
    glow = glow.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    im.alpha_composite(glow)
    d = ImageDraw.Draw(im)
    for bx, by, ph in BULBS:
        a = 0.55 + 0.45 * (math.sin(t * 2.2 + ph) + 1) / 2
        c = tuple(int(v * (0.75 + 0.25 * a)) for v in (255, 214, 140))
        d.ellipse([bx - 11, by - 13, bx + 11, by + 13], fill=c + (255,))
        d.ellipse([bx - 4, by - 8, bx + 2, by - 2], fill=(255, 250, 232, 255))


# ---------- Polaroids (abstrakte Buehnenbilder, keine Personen) ----------
def stage_pic(w, h, hue, seed):
    r = random.Random(seed)
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None, :]
    top = np.array(hue[0], float)
    bot = np.array(hue[1], float)
    img = top * (1 - yy[..., None]) + bot * yy[..., None]
    img = img * np.ones((1, w, 1))
    # Scheinwerferkegel
    for k in range(3):
        cx = r.uniform(.2, .8)
        cone = np.clip(1 - np.abs(xx - cx - (yy - .1) * r.uniform(-.25, .25)) / (0.05 + yy * .22), 0, 1) ** 2
        img += cone[..., None] * np.array([255, 230, 180]) * 0.35
    # Buehnenboden-Spot
    spot = np.clip(1 - np.sqrt(((xx - .5) * 1.6) ** 2 + ((yy - .82) * 5) ** 2), 0, 1)
    img += spot[..., None] * np.array([255, 220, 160]) * 0.5
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    # Vorhang links/rechts
    cw = int(w * .14)
    for side in (0, 1):
        for k in range(5):
            x0 = (k * cw / 5) if side == 0 else (w - cw + k * cw / 5)
            d.rectangle([x0, 0, x0 + cw / 5 - 2, h], fill=(110 + k * 8, 14, 30))
    d.rectangle([0, 0, w, int(h * .08)], fill=(120, 16, 34))
    # Lichtpunkte
    for _ in range(18):
        sx, sy = r.uniform(0, w), r.uniform(0, h * .5)
        rr = r.uniform(2, 6)
        d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, 236, 190))
    return im.filter(ImageFilter.GaussianBlur(1.6))


def polaroid(caption, hue, seed, pw=420):
    ph = int(pw * 1.2)
    card = Image.new("RGBA", (pw, ph), (252, 250, 244, 255))
    pic = stage_pic(pw - 50, pw - 50, hue, seed)
    card.paste(pic, (25, 25))
    d = ImageDraw.Draw(card)
    f = serif_i(40, 600)
    tw = d.textlength(caption, font=f)
    if tw > pw - 40:
        f = serif_i(34, 600)
        tw = d.textlength(caption, font=f)
    d.text(((pw - tw) / 2, pw - 25 + (ph - pw + 25) / 2 - 26), caption, font=f, fill=INK)
    return card


PICS = [  # Bildunterschrift, Farben, Ziel-x, Ziel-y (Mitte), Winkel, Start
    ("Erste Reihe!", ((40, 20, 70), (150, 40, 60)), 290, 730, -6, 5.2),
    ("Gänsehaut beim Finale", ((20, 30, 70), (190, 120, 50)), 790, 760, 5, 6.2),
    ("Endlich mit Mama", ((70, 20, 40), (200, 90, 70)), 300, 1290, 4, 7.2),
    ("Standing Ovations", ((30, 14, 40), (210, 160, 70)), 780, 1320, -5, 8.2),
]
CARDS = [polaroid(c, hue, i * 5 + 3) for i, (c, hue, *_r) in enumerate(PICS)]


def pin(d, x, y):
    d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=(170, 24, 44, 255))
    d.ellipse([x - 7, y - 9, x - 1, y - 3], fill=(255, 190, 190, 255))


def shadowed(im, card, cx, cy, ang, alpha=1.0, scale=1.0):
    c = card
    if scale != 1.0:
        c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)), Image.LANCZOS)
    c = c.rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (c.size[0] + 80, c.size[1] + 80), (0, 0, 0, 0))
    m = c.split()[3].point(lambda v: int(v * .45 * alpha))
    sh.paste((60, 30, 20, 255), (40, 52), m)
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    im.alpha_composite(sh, (int(cx - sh.size[0] / 2), int(cy - sh.size[1] / 2 + 14)))
    if alpha < 1:
        r, g, b, a = c.split()
        c = Image.merge("RGBA", (r, g, b, a.point(lambda v: int(v * alpha))))
    im.alpha_composite(c, (int(cx - c.size[0] / 2), int(cy - c.size[1] / 2)))
    d = ImageDraw.Draw(im)
    if alpha > .9:
        pin(d, cx + math.sin(math.radians(ang)) * c.size[1] * .38, cy - c.size[1] * .4)


DUR = 20.0


def frame_at(t):
    im = WALL.copy()
    # leichter Kamera-Drift über die Wand
    lights(im, t)
    # --- Szene 1: Hook (0 – 3.3)
    if t < 3.5:
        a = 1.0 if t < 3.0 else fade(t, 0, 3.4, 0, .35)
        ctext(im, "Das schönste Geschenk 2026?", serif(104, 800), 800, INK, maxw=900, alpha=a)
        a2 = fade(t, 0.9, 3.4, .45, .35)
        ctext(im, "Lag nicht unterm Baum.", serif_i(76, 600), 1130, WINE, alpha=a2, dy=(1 - ease((t - .9) / .45)) * 30)
    # --- Szene 2: Auflösung (3.3 – 5.4)
    if 3.2 <= t < 5.6:
        a = fade(t, 3.3, 5.5, .4, .35)
        ctext(im, "Es war ein Abend\nim Theater.", serif(110, 800), 860, WINE, alpha=a)
        for k in range(5):
            p = ease((t - 3.9 - k * .1) / .3)
            if p > 0:
                star(ImageDraw.Draw(im), W / 2 + (k - 2) * 90, 1120, 22 * p * a, GOLD + (int(255 * a),), points=5)
    # --- Szene 3: Polaroid-Wand (5.2 – 12.6)
    if 5.0 <= t < 15.6:
        dim = 1.0
        for i, ((cap, hue, tx, ty, ang, st), card) in enumerate(zip(PICS, CARDS)):
            p = (t - st) / .55
            if p <= 0:
                continue
            k = back(p)
            cx = tx + (1 - ease(p)) * (W / 2 - tx) * .4
            cy = ty - (1 - ease(p)) * 260
            sc = 1.18 - 0.18 * k
            al = min(1, ease(p * 1.6)) * fade(t, 5.0, 15.5, .01, .5)
            if t > 12.4:
                al *= 1 - 0.55 * ease((t - 12.4) / .5)
            shadowed(im, card, cx, cy, ang * k, alpha=al, scale=sc)
        a = fade(t, 5.4, 9.0, .4, .3)
        ctext(im, "Jeder dieser Abende …", serif(78, 800), 360, INK, alpha=a)
        a = fade(t, 9.0, 12.5, .4, .3)
        ctext(im, "… verdient ein Zuhause.", serif(78, 800), 360, WINE, alpha=a)
    # --- Szene 4: Frage (12.6 – 15.6)
    if 12.5 <= t < 15.7:
        a = fade(t, 12.6, 15.6, .4, .35)
        veil = Image.new("RGBA", (W, H), (244, 234, 216, int(185 * a)))
        im.alpha_composite(veil)
        ctext(im, "Wer stand an deinem Abend auf der Bühne?", serif(92, 800), 830, INK, maxw=900, alpha=a)
        a2 = fade(t, 13.4, 15.6, .4, .35)
        ctext(im, "Weißt du es noch?", serif_i(70, 600), 1160, WINE, alpha=a2)
    # --- Szene 5: Endkarte (15.5 – 20)
    if t >= 15.4:
        a = ease((t - 15.4) / .5)
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([110, 470, W - 110, 1500], radius=34, fill=(252, 249, 242, int(250 * a)))
        cd.rounded_rectangle([132, 492, W - 132, 1478], radius=26, outline=GOLD + (int(255 * a),), width=3)
        im.alpha_composite(card)
        ctext(im, "M Y C A S T L I T H", sans(36, 800), 600, GOLD, alpha=a)
        ctext(im, "Dein Musical-Tagebuch", serif_i(56, 500), 680, WINE, alpha=a)
        a2 = ease((t - 15.8) / .5)
        ctext(im, "Halte jeden Theaterabend fest – mit Besetzung, Platz & Foto.", serif(66, 800), 920,
              INK, maxw=760, alpha=a2)
        p = back((t - 16.4) / .5)
        if p > 0:
            d = ImageDraw.Draw(im)
            fc = sans(42, 800)
            txt = "Kostenlos laden · Link in Bio"
            tw = d.textlength(txt, font=fc)
            s = max(p, .01)
            bw, bh = (tw + 110) * s, 108 * s
            d.rounded_rectangle([W / 2 - bw / 2, 1200 - bh / 2, W / 2 + bw / 2, 1200 + bh / 2], radius=bh / 2, fill=WINE)
            if p > .85:
                d.text(((W - tw) / 2, 1200 - 27), txt, font=fc, fill=CREAM)
        a3 = ease((t - 16.9) / .5)
        ctext(im, "App Store & Google Play", sans(38, 700), 1340, (120, 86, 70), alpha=a3)
    return im


if __name__ == "__main__":
    ts = sys.argv[1:]
    if ts:
        for s in ts:
            frame_at(float(s)).convert("RGB").save(f"/tmp/p13_{s}.jpg", quality=85)
    else:
        render(frame_at, DUR, "../reels/33_weihnachten-schoenstes-geschenk_reel.mp4", "/tmp/fr13")
