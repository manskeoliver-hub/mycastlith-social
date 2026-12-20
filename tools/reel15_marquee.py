"""Reel 15: Broadway-Leuchtreklame animiert – Birnen-Lauflicht, Steckbuchstaben werden einzeln gesteckt, Zahl zählt hoch.
Thema: Social Proof mit echter Zahl (Theaterabende in MyCastLith).
Aufruf: python3 reel15_marquee.py ZAHL [zeiten...]   z. B. python3 reel15_marquee.py 2383"""
import sys, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, GOLD, GOLD_LIGHT
from reelkit import W, H, ease, back, fade, ctext, render

NUM = int(sys.argv[1]) if len(sys.argv) > 1 else 2383
ROUND = NUM // 100 * 100  # "über 2.300"


def de(n):
    return f"{n:,}".replace(",", ".")


CREAM = (255, 244, 230)
PINK = (255, 150, 180)

# ---------- Nacht + Bokeh ----------
rng = random.Random(8)
y = np.linspace(0, 1, H)[:, None]
top = np.array([22, 14, 48]); bot = np.array([62, 10, 30])
bg = (top * (1 - y)[..., None] + bot * y[..., None]).repeat(W, axis=1).astype(np.uint8)
BG = Image.fromarray(bg, "RGB").convert("RGBA")
BOK = []
cols = [(255, 190, 90), (255, 120, 150), (120, 150, 255), (255, 230, 170)]
for _ in range(60):
    BOK.append((rng.uniform(0, W), rng.uniform(0, H), rng.uniform(10, 46), rng.choice(cols), rng.uniform(25, 80),
                rng.uniform(0, 6.3)))

# ---------- Marquee-Geometrie ----------
X0, Y0, X1, Y1 = 80, 560, W - 80, 1240
BULBS = []
step = 46
for x in range(X0 - 4, X1 + 6, step):
    BULBS.append((x, Y0 - 13))
for yy in range(Y0 + step - 10, Y1 - 10, step):
    BULBS.append((X1 + 13, yy))
for x in reversed(range(X0 - 4, X1 + 6, step)):
    BULBS.append((x, Y1 + 13))
for yy in reversed(range(Y0 + step - 10, Y1 - 10, step)):
    BULBS.append((X0 - 13, yy))

ROW_Y = [Y0 + 170, Y0 + 300, Y0 + 430]
ROW_H = 112
FR = sans(80, 900)


def base_frame(t):
    im = BG.copy()
    bok = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bok)
    for bx, by, r, c, a, ph in BOK:
        aa = a * (0.7 + 0.3 * math.sin(t * 1.3 + ph))
        yy_ = (by - t * 12) % H
        bd.ellipse([bx / 2 - r / 2, yy_ / 2 - r / 2, bx / 2 + r / 2, yy_ / 2 + r / 2], fill=c + (int(aa),))
    im.alpha_composite(bok.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([X0 - 26, Y0 - 26, X1 + 26, Y1 + 26], radius=30, fill=(110, 12, 30))
    d.rounded_rectangle([X0 - 26, Y0 - 26, X1 + 26, Y1 + 26], radius=30, outline=GOLD, width=4)
    d.rectangle([X0, Y0, X1, Y1], fill=(24, 8, 14))
    # Lauflicht: jede 3. Birne heller, wandert
    n = len(BULBS)
    head = int(t * 14)
    glow = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    on = []
    for i, (bx, by) in enumerate(BULBS):
        lit = ((i - head) % 3 == 0)
        on.append(lit)
        gd.ellipse([bx / 4 - 7, by / 4 - 7, bx / 4 + 7, by / 4 + 7], fill=(255, 200, 110, 170 if lit else 70))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im)
    for (bx, by), lit in zip(BULBS, on):
        d.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(255, 230, 165) if lit else (190, 150, 100))
        if lit:
            d.ellipse([bx - 5, by - 6, bx + 2, by + 1], fill=(255, 252, 235))
    # Neon-Name oben im Marquee
    ft = serif_i(80, 700)
    name = "MyCastLith"
    tw = d.textlength(name, font=ft)
    flick = 1.0 if (t > 0.35 or int(t * 20) % 2) else 0.4
    neon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(neon).text(((W - tw) / 2, Y0 + 28), name, font=ft, fill=(255, 120, 160, int(255 * flick)))
    ng = neon.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(3)).resize((W, H))
    im.alpha_composite(ng)
    im.alpha_composite(ng)
    d = ImageDraw.Draw(im)
    d.text(((W - tw) / 2, Y0 + 28), name, font=ft, fill=(255, 232, 240))
    fs = sans(28, 800)
    s = "DAS MUSICAL-TAGEBUCH  ·  TÄGLICH GEÖFFNET"
    tw = d.textlength(s, font=fs)
    d.text(((W - tw) / 2, Y1 - 58), s, font=fs, fill=GOLD_LIGHT)
    return im


def board(im, rows, t0, t, fill_time=1.0, fixed=None):
    """Steckbuchstaben: Buchstaben erscheinen nacheinander ab t0."""
    d = ImageDraw.Draw(im)
    total = sum(len(r) for r in rows)
    k = 0
    for i, r in enumerate(rows):
        yy = ROW_Y[i]
        d.rectangle([X0 + 36, yy, X1 - 36, yy + ROW_H], fill=(248, 244, 232))
        for gx in range(X0 + 36, X1 - 36, 58):
            d.line([(gx, yy + 4), (gx, yy + ROW_H - 4)], fill=(228, 222, 206), width=1)
        if not r:
            continue
        f = sans(112, 900) if (i == 0 and r[:1].isdigit()) else FR
        tw = d.textlength(r, font=f)
        if tw > (X1 - X0 - 100):
            f = sans(int(80 * (X1 - X0 - 100) / tw), 900)
            tw = d.textlength(r, font=f)
        x = (W - tw) / 2
        for ch in r:
            cw = d.textlength(ch, font=f)
            ts = t0 + fill_time * k / max(total, 1)
            p = ease((t - ts) / .12) if fixed is None else 1
            if p > 0 and ch != " ":
                asc_ = f.getbbox("0")
                oy = yy + (ROW_H - (asc_[3] - asc_[1])) / 2 - asc_[1]
                d.text((x, oy - (1 - p) * 26), ch, font=f, fill=(18, 12, 14))
            x += cw
            k += 1


DUR = 17.0


def frame_at(t):
    im = base_frame(t)
    # Szene 1 (0–5): Zahl zählt hoch
    if t < 5.0:
        a = 1.0 if t < 4.6 else fade(t, 0, 4.95, 0, .35)
        ctext(im, "So viele Theaterabende sind schon in MyCastLith:", serif(70, 800), 390, CREAM, maxw=940,
              alpha=a, shadow=(0, 0, 0))
        n = int(round(NUM * (0.55 + 0.45 * ease(min(t / 2.2, 1)))))
        board(im, [de(max(n, 1)), "THEATERABENDE", "EINGETRAGEN"], 0, t, fixed=True)
        a2 = fade(t, 2.6, 4.95, .4, .35)
        ctext(im, f"Über {de(ROUND)} Erinnerungen – gerettet.", serif_i(60, 600), 1420, PINK, alpha=a2,
              shadow=(0, 0, 0))
    # Szene 2 (5–9.4)
    elif t < 9.4:
        board(im, ["JEDER ABEND", "JEDE BESETZUNG", "FÜR IMMER"], 5.0, t, fill_time=1.6)
        a = fade(t, 5.6, 9.35, .4, .35)
        ctext(im, "Wer stand auf der Bühne?", serif(66, 800), 400, CREAM, alpha=a, shadow=(0, 0, 0))
        a2 = fade(t, 6.8, 9.35, .4, .35)
        ctext(im, "Wo saßt du? Wie war's?\nAlles bleibt.", serif_i(58, 600), 1440, PINK, alpha=a2, shadow=(0, 0, 0))
    # Szene 3 (9.4–12.8)
    elif t < 12.8:
        blink = 1 if int((t - 9.4) * 3) % 2 == 0 or t > 10.6 else 0
        board(im, ["UND DEIN", "ABEND?" if blink else "", "FEHLT NOCH"], 9.4, t, fill_time=1.1)
        a = fade(t, 9.6, 12.75, .4, .35)
        ctext(im, "Deine Shows gehören dazu.", serif(66, 800), 400, CREAM, alpha=a, shadow=(0, 0, 0))
        a2 = fade(t, 10.4, 12.75, .4, .35)
        ctext(im, "Welcher Abend 2026 war dein schönster?", serif_i(56, 600), 1440, PINK, maxw=900, alpha=a2,
              shadow=(0, 0, 0))
    # Endkarte (12.8–17)
    else:
        board(im, ["KOSTENLOS", "IM APP STORE", "& GOOGLE PLAY"], 12.8, t, fill_time=1.0)
        a = ease((t - 12.9) / .5)
        ctext(im, "Dein Musical-Tagebuch: jeder Abend, jede Besetzung, für immer.", serif(58, 800), 390, CREAM,
              maxw=940, alpha=a, shadow=(0, 0, 0))
        p = back((t - 13.6) / .5)
        if p > 0:
            d = ImageDraw.Draw(im)
            cta = "Jetzt laden · Link in Bio"
            fc = sans(44, 800)
            tw = d.textlength(cta, font=fc)
            s = max(p, .01)
            bw, bh = (tw + 110) * s, 110 * s
            d.rounded_rectangle([W / 2 - bw / 2, 1420 - bh / 2, W / 2 + bw / 2, 1420 + bh / 2], radius=bh / 2,
                                fill=(255, 205, 90))
            if p > .85:
                d.text(((W - tw) / 2, 1420 - 28), cta, font=fc, fill=(40, 10, 16))
    return im


if __name__ == "__main__":
    ts = sys.argv[2:]
    if ts:
        for s in ts:
            frame_at(float(s)).convert("RGB").save(f"/tmp/p15_{s}.jpg", quality=85)
    else:
        render(frame_at, DUR, "../reels/35_social-proof-leuchtreklame_reel.mp4", "/tmp/fr15")
