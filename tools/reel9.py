"""Reel 9: Chat-Reel "Die Frage" – heller Messenger-Look, Aufloesung mit echter App."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, wrap, GOLD, GOLD_DARK

W, H, FPS = 1080, 1920, 30
DUR = 24.0
OUT = "./frames9"
os.makedirs(OUT, exist_ok=True)

BG = (247, 243, 238)
WINE = (128, 14, 36)
WINE_D = (92, 8, 26)
GREY = (233, 230, 226)
TXT = (28, 22, 24)
MUTED = (130, 120, 118)

# ---------- Layout ----------
HOOK_Y = (150, 330)
HEAD_Y = (350, 470)
CHAT_TOP, CHAT_BOT = 490, 1560
INPUT_Y = (1580, 1676)
PADX = 54
MAXB = 720  # max bubble width


def ease(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def rr_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


def bubble_text(text, side):
    f = sans(40, 500)
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = wrap(text, f, MAXB - 70, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.22)
    tw = max(d.textlength(l, font=f) for l in lines)
    w, h = int(tw + 70), int(lh * len(lines) + 46)
    fill = WINE if side == "R" else GREY
    col = (252, 244, 232) if side == "R" else TXT
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = Image.new("RGBA", (w, h), fill + (255,))
    im.paste(base, (0, 0), rr_mask(w, h, 40))
    dd = ImageDraw.Draw(im)
    y = 22
    for l in lines:
        dd.text((35, y), l, font=f, fill=col)
        y += lh
    return im


def bubble_image():
    src = Image.open("./shots/profil.jpg").convert("RGB")
    crop = src.crop((0, 770, 945, 1700))
    tw = 600
    crop = crop.resize((tw, int(crop.size[1] * tw / crop.size[0])), Image.LANCZOS)
    pad = 10
    w, h = crop.size[0] + 2 * pad, crop.size[1] + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste(Image.new("RGBA", (w, h), WINE + (255,)), (0, 0), rr_mask(w, h, 40))
    im.paste(crop, (pad, pad), rr_mask(crop.size[0], crop.size[1], 32))
    return im


def typing_bubble(t, side):
    w, h = 150, 86
    fill = WINE if side == "R" else GREY
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste(Image.new("RGBA", (w, h), fill + (255,)), (0, 0), rr_mask(w, h, 40))
    d = ImageDraw.Draw(im)
    for i in range(3):
        ph = (t * 3.2 - i * 0.33) % 1
        a = 0.45 + 0.55 * max(0, math.sin(ph * math.pi))
        dy = -7 * max(0, math.sin(ph * math.pi))
        c = (252, 244, 232) if side == "R" else (110, 100, 100)
        c = tuple(int(v * a + (fill[k]) * (1 - a)) for k, v in enumerate(c))
        cx = 45 + i * 30
        d.ellipse([cx - 9, 43 - 9 + dy, cx + 9, 43 + 9 + dy], fill=c)
    return im


# ---------- Drehbuch: (erscheint_bei, seite, inhalt) ----------
SCRIPT = [
    (0.0, "L", "Weißt du noch, wer bei unserem allerersten Musical die Hauptrolle gespielt hat?"),
    (2.7, "L", "Ich krieg's einfach nicht mehr zusammen."),
    (4.6, "R", "Oh nein … war das 2016? Oder 2017?"),
    (6.2, "R", "Das Ticket hab ich auch nicht mehr."),
    (8.3, "L", "Wir waren SO oft zusammen im Theater. Und ich weiß kaum noch was davon."),
    (10.6, "R", "Warte."),
    (12.0, "R", "IMG"),
    (14.4, "R", "143 Shows. Jede Besetzung. Jeder Platz. Alles in meinem Tagebuch."),
    (16.7, "L", "WAS?! Seit wann hast du das?"),
    (18.2, "L", "Schick mir die App. Sofort."),
]
TYPE_LEAD = 0.85
GAP = 18
END_T = 20.3

BUB = [bubble_image() if c == "IMG" else bubble_text(c, s) for _, s, c in SCRIPT]


def static_base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # Hook-Zeile
    f = serif(58, 800)
    lines = wrap("Die Frage, vor der jeder Musical-Fan Angst hat …", f, 920, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.08)
    y = (HOOK_Y[0] + HOOK_Y[1]) / 2 - lh * len(lines) / 2
    for l in lines:
        tw = d.textlength(l, font=f)
        d.text(((W - tw) / 2, y), l, font=f, fill=WINE_D)
        y += lh
    # Header
    d.line([(PADX, HEAD_Y[1]), (W - PADX, HEAD_Y[1])], fill=(222, 216, 210), width=2)
    cx, cy, r = PADX + 46, (HEAD_Y[0] + HEAD_Y[1]) // 2, 44
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 170, 96))
    fl = serif(46, 700)
    tw = d.textlength("J", font=fl)
    d.text((cx - tw / 2, cy - 32), "J", font=fl, fill=(255, 250, 240))
    d.text((cx + 70, cy - 40), "Jana", font=sans(42, 700), fill=TXT)
    d.text((cx + 70, cy + 8), "Theater-Buddy seit 2012", font=sans(28, 500), fill=MUTED)
    # Eingabezeile
    d.rounded_rectangle([PADX, INPUT_Y[0], W - PADX - 110, INPUT_Y[1]], radius=48, fill=(255, 255, 255),
                        outline=(225, 219, 212), width=2)
    d.text((PADX + 40, INPUT_Y[0] + 28), "Nachricht …", font=sans(34, 500), fill=(170, 160, 156))
    bx = W - PADX - 48
    by = (INPUT_Y[0] + INPUT_Y[1]) // 2
    d.ellipse([bx - 48, by - 48, bx + 48, by + 48], fill=WINE)
    d.polygon([(bx - 16, by - 20), (bx + 22, by), (bx - 16, by + 20), (bx - 8, by)], fill=(255, 245, 232))
    return im


BASE = static_base()


def chat_layer(t):
    """Gibt RGBA-Ebene des Chatbereichs zurueck."""
    items = []  # (img, side, alpha, scale)
    for i, (ts, side, c) in enumerate(SCRIPT):
        if t >= ts:
            p = 1.0 if ts == 0 else ease((t - ts) / 0.28)
            items.append((BUB[i], side, p))
        elif t >= ts - TYPE_LEAD and ts > 0:
            items.append((typing_bubble(t, side), side, ease((t - (ts - TYPE_LEAD)) / 0.2)))
            break
        else:
            break
    # Gesamthoehe (Bubbles mit Hoehe * Einblend-Fortschritt fuer weiches Hochschieben)
    hs = [im.size[1] * min(1, a * 1.0) + GAP for im, _, a in items]
    total = sum(hs)
    area = CHAT_BOT - CHAT_TOP
    y = CHAT_TOP + 20 if total < area - 20 else CHAT_BOT - total
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (im, side, a), hh in zip(items, hs):
        if a < 1:
            s = 0.85 + 0.15 * a
            im2 = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.BILINEAR)
            al = im2.split()[3].point(lambda v: int(v * a))
            im2.putalpha(al)
        else:
            im2 = im
        x = PADX if side == "L" else W - PADX - im2.size[0]
        if y + im2.size[1] > CHAT_TOP - 200:
            lay.alpha_composite(im2, (int(x), int(y)))
        y += hh
    # Ausblenden oben im Chatbereich
    clip = Image.new("L", (W, H), 0)
    cd = ImageDraw.Draw(clip)
    cd.rectangle([0, CHAT_TOP, W, CHAT_BOT + 4], fill=255)
    for k in range(40):
        cd.line([(0, CHAT_TOP + k), (W, CHAT_TOP + k)], fill=int(255 * k / 40))
    a = np.minimum(np.array(lay.split()[3]), np.array(clip))
    lay.putalpha(Image.fromarray(a))
    return lay


def end_card():
    im = Image.new("RGB", (W, H), (250, 244, 234))
    d = ImageDraw.Draw(im)
    # feines Papierkorn
    rng = np.random.default_rng(4)
    n = rng.normal(0, 5, (H, W, 1)).astype(np.int16)
    arr = np.clip(np.array(im).astype(np.int16) + n, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    # Ticket-Rahmen
    x0, y0, x1, y1 = 90, 330, W - 90, 1500
    d.rounded_rectangle([x0, y0, x1, y1], radius=36, outline=GOLD, width=4)
    d.rounded_rectangle([x0 + 18, y0 + 18, x1 - 18, y1 - 18], radius=26, outline=(226, 200, 150), width=2)
    for yy in (y0 + 300,):
        for xx in range(x0 + 50, x1 - 40, 28):
            d.ellipse([xx - 4, yy - 4, xx + 4, yy + 4], fill=(222, 196, 146))

    def ctext(txt, f, y, col, spacing=1.12, maxw=820):
        lines = wrap(txt, f, maxw, d)
        asc, desc = f.getmetrics()
        lh = int((asc + desc) * spacing)
        for l in lines:
            tw = d.textlength(l, font=f)
            d.text(((W - tw) / 2, y), l, font=f, fill=col)
            y += lh
        return y

    f = sans(30, 700)
    s = "M Y C A S T L I T H"
    ctext(s, f, y0 + 120, GOLD_DARK)
    ctext("Dein Musical-Tagebuch", serif_i(46, 500), y0 + 180, WINE)
    y = ctext("Vergiss nie wieder,\nwer für dich auf der Bühne stand.", serif(78, 800), y0 + 380, WINE_D, 1.1, 840)
    y = ctext("Jeder Abend. Jede Besetzung. Jeder Platz. Für immer.", sans(36, 500), y + 40, (90, 70, 70), 1.3, 760)
    # CTA-Pille
    cta = "Kostenlos laden · Link in Bio"
    fc = sans(40, 700)
    tw = d.textlength(cta, font=fc)
    cy = y1 - 200
    d.rounded_rectangle([(W - tw) / 2 - 56, cy - 50, (W + tw) / 2 + 56, cy + 50], radius=50, fill=WINE)
    d.text(((W - tw) / 2, cy - 26), cta, font=fc, fill=(255, 244, 228))
    ctext("Jetzt im App Store & bei Google Play", sans(30, 600), cy + 80, MUTED)
    return im


END = end_card()


def frame_at(t):
    if t < END_T + 0.6:
        im = BASE.copy().convert("RGBA")
        im.alpha_composite(chat_layer(min(t, END_T)))
        im = im.convert("RGB")
    if t >= END_T:
        p = ease((t - END_T) / 0.6)
        if t < END_T + 0.6:
            # Chat zoomt leicht weg, Endkarte blendet ein
            s = 1 + 0.06 * p
            cz = im.resize((int(W * s), int(H * s)), Image.BILINEAR)
            ox, oy = (cz.size[0] - W) // 2, (cz.size[1] - H) // 2
            cz = cz.crop((ox, oy, ox + W, oy + H)).filter(ImageFilter.GaussianBlur(8 * p))
            e = END
            es = 1.04 - 0.04 * p
            ez = e.resize((int(W * es), int(H * es)), Image.BILINEAR)
            ox, oy = (ez.size[0] - W) // 2, (ez.size[1] - H) // 2
            ez = ez.crop((ox, oy, ox + W, oy + H)) if es >= 1 else e
            im = Image.blend(cz, ez, p)
        else:
            im = END
    return im


if __name__ == "__main__":
    only = sys.argv[1:]
    if only:
        for s in only:
            frame_at(float(s)).save(f"./s9_{s}.jpg", quality=88)
    else:
        n = int(DUR * FPS)
        for i in range(n):
            frame_at(i / FPS).save(f"{OUT}/f{i:04d}.jpg", quality=92)
