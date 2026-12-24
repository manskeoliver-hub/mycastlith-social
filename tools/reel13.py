"""Reel 13: "Die 5 Phasen beim Ticketkauf" – Ticket-Abriss-Look, App (Countdown) als Pointe."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS
from reel5 import phone

OUT = "./frames13"
WINE = (128, 14, 36)
WINE_D = (70, 6, 20)
PAPER = (250, 241, 224)
INK = (40, 14, 20)

BG = velvet(W, H, seed=33, dark=0.25, spot=True).convert("RGBA")

PHASES = [
    ("Nur mal gucken.", "Ganz unverbindlich. Wirklich."),
    ("Sitzplan-Analyse", "Reihe 7 oder Reihe 8? Eine Stunde später …"),
    ("Der Warenkorb.", "Zwei Tickets. Dein Konto schaut weg."),
    ("„Jetzt kaufen“", "Herzrasen. Ladekreis. Bestätigung. JA!"),
]
HOOK_T = 2.6
STEP = 2.7
P5_T = HOOK_T + 4 * STEP          # 13.4
END_T = P5_T + 5.0                # 18.4
DUR = END_T + 4.6                 # 23.0


def ticket(num, title, sub):
    tw, th = 920, 560
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw - 1, th - 1], radius=34, fill=PAPER + (255,))
    # Kerben an der Abrisslinie
    sx = 250
    for yy in (0, th):
        d.ellipse([sx - 30, yy - 30, sx + 30, yy + 30], fill=(0, 0, 0, 0))
    # Perforation
    for yy in range(46, th - 40, 26):
        d.ellipse([sx - 4, yy - 4, sx + 4, yy + 4], fill=(205, 180, 140, 255))
    # Abriss: Nummer
    d.rounded_rectangle([22, 22, sx - 26, th - 22], radius=22, fill=WINE + (255,))
    fs = sans(30, 800)
    lab = "PHASE"
    d.text(((sx - d.textlength(lab, font=fs)) / 2, 150), lab, font=fs, fill=(240, 205, 140))
    fn = serif(210, 900)
    n = str(num)
    d.text(((sx - d.textlength(n, font=fn)) / 2, 175), n, font=fn, fill=PAPER)
    # Text rechts
    ft = serif(66, 900)
    lines = wrap(title, ft, tw - sx - 80, d)
    y = 120 if len(lines) == 1 else 90
    for l in lines:
        d.text((sx + 50, y), l, font=ft, fill=WINE_D)
        y += 80
    fsub = serif_i(42, 500)
    y += 24
    for l in wrap(sub, fsub, tw - sx - 90, d):
        d.text((sx + 50, y), l, font=fsub, fill=(110, 70, 70))
        y += 56
    # kleine Zeile unten
    d.text((sx + 50, th - 80), "ADMIT ONE  ·  MUSICALFAN", font=sans(24, 800), fill=(190, 160, 120))
    return im


TICKETS = [ticket(i + 1, *p) for i, p in enumerate(PHASES)]
T5 = ticket(5, "Der Countdown läuft.", "Und jeden Tag ein bisschen mehr Gänsehaut.")

HOOK1 = text_layer("Die 5 Phasen", serif(120, 900), 760)
HOOK2 = text_layer("beim Ticketkauf", serif_i(88, 600), 900, gold=False)
HOOK3 = text_layer("Phase 3 tut weh …", sans(54, 800), 1090)
PH = phone("./shots/geplant.jpg")
APP1 = text_layer("Phase 5 – mit MyCastLith:", sans(46, 800), 300, gold=True)
TOP = text_layer("Die 5 Phasen beim Ticketkauf", serif(58, 800), 520)
END1 = text_layer("In welcher Phase bist du gerade?", serif(74, 900), 700, maxw=900)
END2 = text_layer("Kommentier die Nummer & schick's deiner Musical-Crew", serif_i(46, 500), 900, gold=False, maxw=860)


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


def logo_layer(cy):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    logo(im, cy, 96, sub=False)
    m = im.convert("L").point(lambda v: 255 if v > 8 else 0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(im.convert("RGBA"), (0, 0), m)
    return lay


LOGO = logo_layer(1085)
SUB = text_layer("Dein Musical-Tagebuch – Countdown, jeder Abend, jede Besetzung.", serif_i(40, 500), 1255, gold=False, maxw=880)
PILL = pill_layer("App Store & Google Play", 1400, sans(44, 800))
BIO = text_layer("App Store & Google Play · Link in Bio", sans(38, 700), 1520, gold=True)


def place_ticket(im, tk, t_in, t_out, t, cy=980):
    """Ticket faehrt von rechts herein, wird beim Abgang nach links 'abgerissen'."""
    if t < t_in or t > t_out + 0.5:
        return
    pin = ease((t - t_in) / 0.45)
    pout = ease((t - t_out) / 0.45) if t > t_out else 0
    x = int((W - tk.size[0]) / 2 + (1 - pin) * 900 - pout * 1100)
    ang = (1 - pin) * -6 + pout * 8
    r = tk.rotate(ang, resample=Image.BICUBIC, expand=True)
    # Schatten
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = r.split()[3].point(lambda v: int(v * 0.45))
    blk = Image.new("RGBA", r.size, (0, 0, 0, 255))
    blk.putalpha(a)
    sh.paste(blk, (x + 14, cy - r.size[1] // 2 + 26), blk)
    sh = sh.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(6)).resize((W, H))
    alpha = min(pin, 1 - pout)
    im.alpha_composite(with_alpha(sh, alpha))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(r, (x, cy - r.size[1] // 2), r)
    im.alpha_composite(with_alpha(lay, alpha))


def frame_at(t):
    im = BG.copy()
    # Hook (ab Bild 1 sichtbar)
    im.alpha_composite(with_alpha(HOOK1, fade(t, -1, HOOK_T, fi=0.01, fo=0.4)))
    im.alpha_composite(with_alpha(HOOK2, fade(t, -1, HOOK_T, fi=0.01, fo=0.4)))
    im.alpha_composite(with_alpha(HOOK3, fade(t, 0.5, HOOK_T, fi=0.3, fo=0.4)))
    # Phasen 1-4
    im.alpha_composite(with_alpha(TOP, fade(t, HOOK_T, P5_T - 0.2, fi=0.4, fo=0.3)))
    for i, tk in enumerate(TICKETS):
        tin = HOOK_T - 0.2 + i * STEP
        place_ticket(im, tk, tin, tin + STEP - 0.3, t)
    # Phase 5: Ticket oben klein + Handy mit Countdown
    if P5_T - 0.3 < t < END_T + 0.5:
        a = fade(t, P5_T - 0.2, END_T, fi=0.4, fo=0.5)
        small = T5.resize((int(T5.size[0] * 0.72), int(T5.size[1] * 0.72)), Image.LANCZOS)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        p = ease((t - (P5_T - 0.2)) / 0.5)
        lay.paste(small, ((W - small.size[0]) // 2, int(330 + (1 - p) * -200)), small)
        im.alpha_composite(with_alpha(lay, a))
        if t > P5_T + 1.1:
            q = ease((t - P5_T - 1.1) / 0.8)
            sc = 0.74
            ph = PH.resize((int(PH.size[0] * sc), int(PH.size[1] * sc)), Image.LANCZOS)
            lay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            lay2.paste(ph, ((W - ph.size[0]) // 2, int(760 + (1 - q) * 600)), ph)
            im.alpha_composite(with_alpha(lay2, min(q, a)))
            im.alpha_composite(with_alpha(sparkle_layer(t, 4), min(q, a) * 0.7))
    # Ende
    if t > END_T - 0.1:
        im.alpha_composite(with_alpha(END1, fade(t, END_T, 99, fi=0.4)))
        im.alpha_composite(with_alpha(END2, fade(t, END_T + 0.4, 99, fi=0.4)))
        im.alpha_composite(with_alpha(LOGO, fade(t, END_T + 0.9, 99, fi=0.5)))
        im.alpha_composite(with_alpha(SUB, fade(t, END_T + 1.2, 99, fi=0.5)))
        im.alpha_composite(with_alpha(PILL, ease((t - END_T - 1.5) / 0.4)))
        im.alpha_composite(with_alpha(BIO, fade(t, END_T + 1.8, 99, fi=0.4)))
    return im.convert("RGB")


if __name__ == "__main__":
    ts = sys.argv[1:]
    if ts:
        for s in ts:
            frame_at(float(s)).save(f"./s13_{s}.jpg", quality=88)
    else:
        os.makedirs(OUT, exist_ok=True)
        for k in range(int(DUR * FPS)):
            frame_at(k / FPS).save(f"{OUT}/f{k:04d}.jpg", quality=92)
