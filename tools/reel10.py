"""Reel 10: "Dein Musical-Jahr 2026" – Jahresrueckblick-Stil, grosse Zahlen, Farbflaechen, Kreis-Wipes.
Aufruf: python3 reel10.py de|en [zeiten...]"""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, wrap, star

LANG = sys.argv[1] if len(sys.argv) > 1 else "de"
W, H, FPS = 1080, 1920, 30

WINE = (128, 14, 36)
GOLD = (222, 178, 92)
PLUM = (46, 14, 54)
CREAM = (250, 240, 222)
CORAL = (226, 86, 74)
NIGHT = (14, 18, 44)
INK = (24, 10, 14)

T = {
    "de": dict(
        hook1="Dein Musical-Jahr", hook2="2026", hook3="ist da.",
        n1="Abende im Theater",
        top_k="Dein meistgesehenes Musical", top_n="Wicked",
        perf_k="Deine Lieblingsdarstellerin", perf_s="so oft auf der Bühne gesehen",
        seat_k="Dein Glücksplatz", seat="Reihe 5 · Platz 12",
        cities="Städte", theatres="Theater",
        ask1="Und du?", ask2="Kennst du DEINE Zahlen?",
        end1="Jeder Abend.\nJede Besetzung.", end2="Für immer.",
        cta="Kostenlos laden · Link in Bio", small="Android jetzt · iPhone folgt",
    ),
    "en": dict(
        hook1="Your year on stage", hook2="2026", hook3="is ready.",
        n1="nights at the theatre",
        top_k="Your most-seen musical", top_n="Wicked",
        perf_k="Your favourite performer", perf_s="times seen on stage",
        seat_k="Your lucky seat", seat="Row E · Seat 12",
        cities="cities", theatres="theatres",
        ask1="And you?", ask2="Do you know YOUR numbers?",
        end1="Every night.\nEvery cast.", end2="Forever.",
        cta="Free download · Link in bio", small="Google Play now · iPhone soon",
    ),
}[LANG]

# (dauer, hintergrund, akzent)
SLIDES = [
    (2.6, NIGHT, GOLD),   # Hook
    (2.4, WINE, GOLD),    # 38 Abende
    (2.5, GOLD, WINE),    # Top-Musical 13x
    (2.5, PLUM, CORAL),   # Lieblingsdarsteller 9x
    (2.3, CORAL, CREAM),  # Gluecksplatz
    (2.4, NIGHT, GOLD),   # Staedte / Theater
    (2.3, WINE, GOLD),    # Und du?
    (4.2, CREAM, WINE),   # Ende
]
STARTS = np.cumsum([0] + [s[0] for s in SLIDES])
DUR = float(STARTS[-1])
WIPE = 0.38


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def back(x):
    x = min(max(x, 0.0), 1.0)
    c = 1.6
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def ctext(im, txt, f, cy, col, maxw=920, spacing=1.08, alpha=1.0, dy=0):
    d = ImageDraw.Draw(im)
    lines = wrap(txt, f, maxw, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * spacing)
    y = cy - lh * len(lines) / 2 + dy
    if alpha < 1:
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
    for l in lines:
        tw = d.textlength(l, font=f)
        if alpha < 1:
            ld.text(((W - tw) / 2, y), l, font=f, fill=col + (int(255 * alpha),))
        else:
            d.text(((W - tw) / 2, y), l, font=f, fill=col)
        y += lh
    if alpha < 1:
        im.paste(lay, (0, 0), lay)
    return y


def appear(lt, start, dur=0.35):
    p = ease((lt - start) / dur)
    return p, (1 - p) * 60


def shapes(im, idx, lt, bg, acc):
    """Bewegte Kreise/Ringe im Hintergrund."""
    d = ImageDraw.Draw(im)
    rng = random.Random(idx * 7 + 1)
    mix = lambda a, b, k: tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))
    for k in range(3):
        r = rng.uniform(260, 520) * (1 + 0.06 * lt)
        cx = rng.uniform(-100, W + 100) + math.sin(lt * 0.8 + k) * 40
        cy = rng.uniform(0, H) + math.cos(lt * 0.6 + k) * 50
        light = sum(bg) > 400
        col = mix(bg, (0, 0, 0) if light else (255, 255, 255), 0.06 + 0.03 * k) if idx in (0, 5, 7) else mix(bg, acc, 0.13 + 0.05 * k)
        if k == 1:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=26)
        else:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def confetti(im, lt, seed, col, n=40):
    if lt <= 0:
        return
    d = ImageDraw.Draw(im)
    rng = random.Random(seed)
    for _ in range(n):
        x0 = rng.uniform(80, W - 80)
        vy = rng.uniform(260, 520)
        y = -60 + vy * lt + rng.uniform(-300, 0)
        x = x0 + math.sin(lt * 3 + x0) * 30
        if 0 < y < H:
            star(d, x, y, rng.choice([10, 14, 18, 24]), col)


def count(lt, target, start=0.25, dur=1.1):
    p = ease((lt - start) / dur)
    return int(round(target * p))


def slide(idx, lt):
    dur, bg, acc = SLIDES[idx]
    im = Image.new("RGB", (W, H), bg)
    shapes(im, idx, lt, bg, acc)
    txtc = INK if bg in (GOLD, CREAM, CORAL) else CREAM
    if bg == CORAL:
        txtc = CREAM
    if idx == 0:
        a, dy = appear(lt, 0.0, 0.25)
        ctext(im, T["hook1"], serif(96, 800), 640, CREAM, alpha=1.0, dy=0)
        s = 0.85 + 0.15 * back(lt / 0.5)
        f = serif(int(330 * s), 900)
        ctext(im, T["hook2"], f, 930, GOLD)
        a, dy = appear(lt, 0.9)
        ctext(im, T["hook3"], serif_i(84, 600), 1210, CREAM, alpha=a, dy=dy)
    elif idx == 1:
        ctext(im, str(count(lt, 38)), serif(460, 900), 860, GOLD)
        a, dy = appear(lt, 0.5)
        ctext(im, T["n1"], sans(64, 800), 1160, CREAM, alpha=a, dy=dy)
        confetti(im, lt - 1.3, 3, GOLD)
    elif idx == 2:
        a, dy = appear(lt, 0.0, 0.3)
        ctext(im, T["top_k"], sans(52, 800), 560, INK, alpha=a, dy=dy)
        s = back((lt - 0.25) / 0.55)
        if s > 0:
            ctext(im, T["top_n"], serif(int(170 * max(s, 0.01)), 900), 820, WINE)
        a, dy = appear(lt, 0.8)
        ctext(im, f"{count(lt, 13, 0.8, 0.9)}×", serif(300, 900), 1180, WINE, alpha=a, dy=dy)
    elif idx == 3:
        a, dy = appear(lt, 0.0, 0.3)
        ctext(im, T["perf_k"], sans(52, 800), 600, CREAM, alpha=a, dy=dy)
        ctext(im, f"{count(lt, 9, 0.35, 1.0)}×", serif(420, 900), 930, CORAL)
        a, dy = appear(lt, 0.9)
        ctext(im, T["perf_s"], serif_i(64, 600), 1220, CREAM, alpha=a, dy=dy)
        d = ImageDraw.Draw(im)
        for k in range(5):
            p = ease((lt - 1.1 - k * 0.1) / 0.25)
            if p > 0:
                star(d, W / 2 + (k - 2) * 110, 1380, 34 * p, GOLD, points=5)
    elif idx == 4:
        a, dy = appear(lt, 0.0, 0.3)
        ctext(im, T["seat_k"], sans(56, 800), 640, CREAM, alpha=a, dy=dy)
        # Ticket
        p = back((lt - 0.25) / 0.5)
        if p > 0:
            tw, th = int(860 * max(p, .01)), int(330 * max(p, .01))
            tk = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
            td = ImageDraw.Draw(tk)
            td.rounded_rectangle([0, 0, tw - 1, th - 1], radius=int(30 * p), fill=CREAM + (255,))
            for yy in (0, th):
                td.ellipse([tw * .72 - 28 * p, yy - 28 * p, tw * .72 + 28 * p, yy + 28 * p], fill=(0, 0, 0, 0))
            im.paste(tk, ((W - tw) // 2, 900 - th // 2), tk)
            if p > 0.9:
                f = serif(78, 900)
                d = ImageDraw.Draw(im)
                tx = d.textlength(T["seat"], font=f)
                d.text(((W - tx) / 2 - 60, 900 - 52), T["seat"], font=f, fill=WINE)
                star(d, W / 2 + 330, 900, 40, CORAL, points=5)
    elif idx == 5:
        c1 = count(lt, 12, 0.1, 0.9)
        c2 = count(lt, 21, 0.5, 0.9)
        ctext(im, str(c1), serif(300, 900), 640, GOLD)
        ctext(im, T["cities"], sans(60, 800), 850, CREAM)
        a, dy = appear(lt, 0.5)
        ctext(im, str(c2), serif(300, 900), 1150, GOLD, alpha=a, dy=dy)
        ctext(im, T["theatres"], sans(60, 800), 1360, CREAM, alpha=a, dy=dy)
    elif idx == 6:
        a, dy = appear(lt, 0.0, 0.3)
        ctext(im, T["ask1"], serif(170, 900), 780, GOLD, alpha=a, dy=dy)
        a, dy = appear(lt, 0.6)
        ctext(im, T["ask2"], sans(76, 800), 1080, CREAM, maxw=860, alpha=a, dy=dy)
    elif idx == 7:
        d = ImageDraw.Draw(im)
        # Ticket-Rahmen
        d.rounded_rectangle([80, 380, W - 80, 1520], radius=40, outline=GOLD, width=5)
        a, dy = appear(lt, 0.0, 0.3)
        f = sans(34, 800)
        ctext(im, "M Y C A S T L I T H", f, 500, (150, 108, 40), alpha=a)
        ctext(im, "Dein Musical-Tagebuch" if LANG == "de" else "Your musical theatre diary",
              serif_i(54, 500), 580, WINE, alpha=a)
        a, dy = appear(lt, 0.25)
        ctext(im, T["end1"], serif(92, 900), 820, WINE, maxw=900, alpha=a, dy=dy)
        a, dy = appear(lt, 0.55)
        ctext(im, T["end2"], serif_i(110, 700), 1050, CORAL, alpha=a, dy=dy)
        p = back((lt - 0.9) / 0.5)
        if p > 0:
            fc = sans(46, 800)
            tw = d.textlength(T["cta"], font=fc)
            s = max(p, .01)
            bw, bh = (tw + 120) * s, 116 * s
            d.rounded_rectangle([W / 2 - bw / 2, 1260 - bh / 2, W / 2 + bw / 2, 1260 + bh / 2], radius=bh / 2,
                                fill=WINE)
            if p > 0.85:
                d.text(((W - tw) / 2, 1260 - 30), T["cta"], font=fc, fill=CREAM)
        a, dy = appear(lt, 1.2)
        ctext(im, T["small"], sans(36, 700), 1400, (110, 80, 80), alpha=a)
    return im


def frame_at(t):
    i = int(np.searchsorted(STARTS, t, side="right") - 1)
    i = min(i, len(SLIDES) - 1)
    lt = t - STARTS[i]
    cur = slide(i, lt)
    if i > 0 and lt < WIPE:
        prev = slide(i - 1, SLIDES[i - 1][0] + lt)
        p = ease(lt / WIPE)
        r = p * math.hypot(W, H) * 0.55
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=255)
        prev.paste(cur, (0, 0), m)
        cur = prev
    return cur


if __name__ == "__main__":
    times = sys.argv[2:]
    if times:
        for s in times:
            frame_at(float(s)).save(f"./s10_{LANG}_{s}.jpg", quality=88)
    else:
        out = f"./frames10_{LANG}"
        os.makedirs(out, exist_ok=True)
        for k in range(int(DUR * FPS)):
            frame_at(k / FPS).save(f"{out}/f{k:04d}.jpg", quality=92)
        print("dur", DUR)
