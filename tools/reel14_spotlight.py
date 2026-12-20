"""Reel 14: Bühnenscheinwerfer (neuer Look) – dunkle Bühne, wandernder Lichtkegel, echter App-Screen im Handy.
Thema: App-Feature „Geplant“-Countdown („Ticket unterm Weihnachtsbaum?“).
Aufruf: python3 reel14_spotlight.py [zeiten...]"""
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, star, gold_fill, GOLD, GOLD_LIGHT, CREAM
from reelkit import W, H, ease, back, fade, ctext, render

D = os.path.dirname(os.path.abspath(__file__)) + "/"
WINE = (150, 20, 44)

# ---------- Buehne ----------
yy = np.linspace(0, 1, H)[:, None]
xx = np.linspace(0, 1, W)[None, :]
floor = np.clip((yy - .74) / .26, 0, 1)
base = np.stack([10 + 18 * floor + 0 * xx, 6 + 8 * floor + 0 * xx, 10 + 10 * floor + 0 * xx], -1)
STAGE = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
sd = ImageDraw.Draw(STAGE)
# Vorhang-Saum oben (Samt) und Seitenvorhaenge
for k in range(18):
    x0 = k * W / 18
    sd.rectangle([x0, 0, x0 + W / 18 - 3, 120], fill=(96 + (k % 3) * 14, 10, 26))
    sd.ellipse([x0 - 2, 90, x0 + W / 18, 150], fill=(96 + (k % 3) * 14, 10, 26))
for side in (0, 1):
    for k in range(4):
        x0 = k * 26 if side == 0 else W - 104 + k * 26
        sd.rectangle([x0, 0, x0 + 23, H], fill=(70 + k * 10, 8, 20))
STAGE = STAGE.filter(ImageFilter.GaussianBlur(2)).convert("RGBA")
_n = Image.effect_noise((W, H), 12).convert("RGBA")
STAGE = Image.blend(STAGE, _n, 0.025)

SMALL = 4
_xs = np.linspace(0, 1, W // SMALL)[None, :]
_ys = np.linspace(0, 1, H // SMALL)[:, None]


def spotlight(cx, width=.34, strength=1.0, floor_y=.86):
    """Lichtkegel von oben (Quelle ausserhalb) mit Lichtfleck auf dem Boden. cx 0..1."""
    src_x = .5 + (cx - .5) * .35
    xcen = src_x + (cx - src_x) * _ys / floor_y
    half = 0.04 + width * _ys / floor_y * .5
    cone = np.clip(1 - np.abs(_xs - xcen) / half, 0, 1) ** 1.4 * (0.25 + 0.75 * _ys)
    cone *= (_ys < floor_y + .03)
    pool = np.clip(1 - np.sqrt(((_xs - cx) / (width * .62)) ** 2 + ((_ys - floor_y) / .035) ** 2), 0, 1) ** .8
    v = np.clip(cone * .42 + pool * .85, 0, 1) * strength
    a = (v * 255).astype(np.uint8)
    rgb = np.zeros(a.shape + (3,), np.uint8)
    rgb[...] = (255, 236, 196)
    lay = Image.fromarray(np.dstack([rgb, a]), "RGBA").resize((W, H), Image.BILINEAR)
    return lay.filter(ImageFilter.GaussianBlur(6))


def dust(im, t, cx):
    d = ImageDraw.Draw(im)
    import random
    r = random.Random(5)
    for i in range(40):
        y = (r.uniform(0, 1) + t * r.uniform(.01, .04)) % 1
        x = cx * W + (r.uniform(-1, 1)) * (60 + 380 * y)
        a = int(120 * (math.sin(t * 2 + i) + 1) / 2)
        rr = r.choice([1.5, 2, 3])
        d.ellipse([x - rr, 200 + y * 1400 - rr, x + rr, 200 + y * 1400 + rr], fill=(255, 240, 210, a))


# ---------- Handy mit echtem Screen ----------
SW, SH, BEZ = 560, 1080, 16


def phone(path, pan=0.0):
    shot = Image.open(path).convert("RGB")
    sc = SW / shot.size[0]
    full = shot.resize((SW, int(shot.size[1] * sc)), Image.LANCZOS)
    off = int((full.size[1] - SH) * pan) if full.size[1] > SH else 0
    screen = full.crop((0, off, SW, off + SH))
    pw, ph = SW + 2 * BEZ, SH + 2 * BEZ
    img = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=74, fill=(14, 10, 12, 255))
    ring = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(ring).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=74, outline=255, width=4)
    img.paste(gold_fill(pw, ph, vertical=False).convert("RGBA"), (0, 0), ring)
    m = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SH - 1], radius=60, fill=255)
    img.paste(screen, (BEZ, BEZ), m)
    return img


PHONE_CACHE = {}


def get_phone(pan):
    key = round(pan, 3)
    if key not in PHONE_CACHE:
        if len(PHONE_CACHE) > 4:
            PHONE_CACHE.clear()
        PHONE_CACHE[key] = phone(D + "shots/geplant.jpg", pan)
    return PHONE_CACHE[key]


def ticket_img(s=1.0):
    tw, th = int(760 * s), int(300 * s)
    tk = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    g = gold_fill(tw, th, vertical=False).convert("RGBA")
    m = Image.new("L", (tw, th), 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle([0, 0, tw - 1, th - 1], radius=int(28 * s), fill=255)
    for y in (0, th):
        md.ellipse([tw * .7 - 26 * s, y - 26 * s, tw * .7 + 26 * s, y + 26 * s], fill=0)
    tk.paste(g, (0, 0), m)
    d = ImageDraw.Draw(tk)
    for yy_ in range(int(30 * s), th - int(20 * s), int(22 * s)):
        d.line([(tw * .7, yy_), (tw * .7, yy_ + 10 * s)], fill=(120, 80, 30, 255), width=3)
    f = sans(int(30 * s), 800)
    d.text((44 * s, 52 * s), "EINLASS  ·  PARKETT", font=f, fill=(90, 20, 30, 255))
    f2 = serif(int(74 * s), 900)
    d.text((44 * s, 100 * s), "Dein Musical", font=f2, fill=(60, 10, 20, 255))
    f3 = serif_i(int(40 * s), 600)
    d.text((44 * s, 200 * s), "Reihe 7 · Platz 12", font=f3, fill=(90, 30, 30, 255))
    star(d, tw * .85, th / 2, 46 * s, (120, 18, 40, 255), points=5)
    return tk


TICKET = ticket_img(1.0)

DUR = 20.0


def spot_x(t):
    # Lichtkegel wandert sanft
    if t < 3.4:
        return .5 + .05 * math.sin(t * 1.3)
    if t < 6.0:
        return .5 + .18 * math.sin((t - 3.4) * 1.1)
    return .5 + .04 * math.sin(t * .9)


def frame_at(t):
    im = STAGE.copy()
    cx = spot_x(t)
    strength = .85 + .15 * ease(t / .6)
    im.alpha_composite(spotlight(cx, .42 if t < 6 else .62, strength))
    dust(im, t, cx)

    # Szene 1: Hook 0–3.4
    if t < 3.6:
        a = 1.0 if t < 3.1 else fade(t, 0, 3.5, 0, .4)
        ctext(im, "Ticket unterm\nWeihnachtsbaum?", serif(98, 900), 760, GOLD_LIGHT, alpha=a, shadow=(0, 0, 0))
        a2 = fade(t, .8, 3.5, .45, .4)
        ctext(im, "Dann beginnt die Vorfreude genau jetzt.", serif_i(62, 600), 1080, CREAM, maxw=860,
              alpha=a2, dy=(1 - ease((t - .8) / .45)) * 30, shadow=(0, 0, 0))
    # Szene 2: Ticket 3.4–6.2
    if 3.3 <= t < 6.3:
        a = fade(t, 3.4, 6.2, .4, .35)
        ctext(im, "Trag es in MyCastLith ein …", serif(82, 800), 520, CREAM, maxw=900, alpha=a, shadow=(0, 0, 0))
        p = back((t - 3.7) / .6)
        if p > 0:
            s = .7 + .3 * max(p, .01)
            tk = TICKET.resize((int(TICKET.size[0] * s), int(TICKET.size[1] * s)), Image.LANCZOS)
            tk = tk.rotate(-4 + 3 * math.sin(t * 1.2), resample=Image.BICUBIC, expand=True)
            r, g, b, al = tk.split()
            tk = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
            im.alpha_composite(tk, ((W - tk.size[0]) // 2, 940 - tk.size[1] // 2))
    # Szene 3: Handy mit Countdown 6.0–15.0
    if 5.9 <= t < 15.2:
        a = fade(t, 6.0, 15.0, .45, .4)
        k = ease((t - 6.0) / .8)
        pan = 0.0 if t < 10.6 else .32 * ease((t - 10.6) / 1.4)
        ph = get_phone(pan)
        sc = .88 + .06 * k
        p = ph.resize((int(ph.size[0] * sc), int(ph.size[1] * sc)), Image.LANCZOS)
        x = (W - p.size[0]) // 2
        y = int(540 + (1 - k) * 300 + 6 * math.sin(t * 1.4))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sm).rounded_rectangle([x + 10, y + 30, x + p.size[0] - 10, y + p.size[1] + 10], radius=70,
                                             fill=int(190 * a))
        sh.putalpha(sm.filter(ImageFilter.GaussianBlur(34)))
        im.alpha_composite(sh)
        r, g, b, al = p.split()
        p = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
        im.alpha_composite(p, (x, y))
        # goldener Rahmen hebt den gezeigten Bereich hervor (Quellpixel des Screens)
        f_ = SW / 945 * sc
        for (y0s, y1s, st, en) in ((570, 1170, 7.0, 10.6), (1195, 1650, 11.4, 15.0)):
            ha = fade(t, st, en, .4, .35) * (.65 + .35 * math.sin(t * 4))
            if ha > 0:
                hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                hd = ImageDraw.Draw(hl)
                bx0, bx1 = x + (BEZ + 30) * sc, x + p.size[0] - (BEZ + 30) * sc
                by0, by1 = y + BEZ * sc + y0s * f_ - 12, y + BEZ * sc + y1s * f_ + 12
                hd.rounded_rectangle([bx0, by0, bx1, by1], radius=30, outline=GOLD_LIGHT + (int(255 * ha),), width=6)
                glow = hl.filter(ImageFilter.GaussianBlur(10))
                im.alpha_composite(glow)
                im.alpha_composite(hl)
        a1 = fade(t, 6.2, 10.6, .4, .35)
        ctext(im, "… und der Countdown läuft.", serif(66, 800), 330, GOLD_LIGHT, alpha=a1, shadow=(0, 0, 0))
        ctext(im, "Jeden Tag ein Stück näher am Vorhang", serif_i(46, 500), 425, CREAM, alpha=fade(t, 6.6, 10.6, .4, .35),
              shadow=(0, 0, 0))
        a2 = fade(t, 10.8, 15.0, .4, .35)
        ctext(im, "Reise planen & Wunschliste", serif(66, 800), 330, GOLD_LIGHT, alpha=a2, shadow=(0, 0, 0))
        ctext(im, "Alles für dein Musical-Jahr 2027", serif_i(46, 500), 425, CREAM, alpha=fade(t, 11.1, 15.0, .4, .35),
              shadow=(0, 0, 0))
    # Szene 4: Endkarte 14.9–20
    if t >= 14.8:
        a = ease((t - 14.8) / .5)
        ctext(im, "MyCastLith", serif(120, 800), 640, GOLD_LIGHT, alpha=a, shadow=(0, 0, 0))
        ctext(im, "DEIN MUSICAL-TAGEBUCH", sans(36, 700), 760, GOLD, alpha=a)
        a2 = ease((t - 15.3) / .5)
        ctext(im, "Vorfreude ist die schönste Freude –\nund jeder Abend bleibt für immer.", serif_i(58, 600), 950,
              CREAM, maxw=940, alpha=a2, shadow=(0, 0, 0))
        p = back((t - 15.9) / .5)
        if p > 0:
            txt = "App Store & Google Play"
            fc = sans(44, 800)
            d = ImageDraw.Draw(im)
            tw = d.textlength(txt, font=fc)
            s = max(p, .01)
            bw, bh = (tw + 120) * s, 112 * s
            box = [int(W / 2 - bw / 2), int(1200 - bh / 2), int(W / 2 + bw / 2), int(1200 + bh / 2)]
            if box[2] - box[0] > 4 and box[3] - box[1] > 4:
                g = gold_fill(box[2] - box[0], box[3] - box[1]).convert("RGBA")
                m = Image.new("L", g.size, 0)
                ImageDraw.Draw(m).rounded_rectangle([0, 0, g.size[0] - 1, g.size[1] - 1], radius=g.size[1] // 2, fill=255)
                im.paste(g, (box[0], box[1]), m)
            if p > .85:
                d.text(((W - tw) / 2, 1200 - 28), txt, font=fc, fill=(40, 8, 16))
        ctext(im, "Kostenlos laden · Link in Bio", sans(40, 700), 1345, CREAM, alpha=ease((t - 16.4) / .5))
    return im


if __name__ == "__main__":
    ts = sys.argv[1:]
    if ts:
        for s in ts:
            frame_at(float(s)).convert("RGB").save(f"/tmp/p14_{s}.jpg", quality=85)
    else:
        render(frame_at, DUR, "../reels/34_app-countdown-ticket-unterm-baum_reel.mp4", "/tmp/fr14")
