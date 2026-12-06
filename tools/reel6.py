"""Reels Woche KW 50 (10.–15.12.2026). Aufruf:
  python3 reel6.py NAME            -> rendert reels/NAME.mp4
  python3 reel6.py NAME t1 t2 ...  -> Vorschau-Bilder (Kontaktbogen) nach /tmp/s_NAME.jpg
NAME: app | quiz | wunschzettel | typ | vorhang | geschenke
"""
import os, sys, math, subprocess, shutil, random
from PIL import Image, ImageDraw, ImageFilter
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = ROOT + "/tools/shots/"


def L(text, f, cy, gold=True, color=CREAM, maxw=900):
    return text_layer(text, f, cy, maxw=maxw, gold=gold, color=color)


def logo_layer(cy, size):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    logo(im, cy, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(im.convert("RGBA"), (0, 0), im.convert("L").point(lambda v: 255 if v > 8 else 0))
    return lay


def pill_layer(text, cy, size=36):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    pill(im, text, cy, sans(size, 700))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(im.convert("RGBA"), (0, 0), im.convert("L").point(lambda v: 255 if v > 8 else 0))
    return lay


def comp(img, lay, v):
    return Image.alpha_composite(img, with_alpha(lay, v)) if v > 0 else img


def dim(img, a):
    return Image.alpha_composite(img, Image.new("RGBA", (W, H), (12, 2, 6, a)))


BGV = velvet(W, H, seed=601).convert("RGBA")
BGD = stage_dark(W, H, seed=602).convert("RGBA")

# ------------------------------------------------------------------ APP (Screens)
BEZ, SW, SH = 16, 540, 1104


def phone(path, pan=0.0):
    shot = Image.open(path).convert("RGB")
    sc = SW / shot.size[0]
    full = shot.resize((SW, int(shot.size[1] * sc)), Image.LANCZOS)
    off = int((full.size[1] - SH) * pan) if full.size[1] > SH else 0
    screen = full.crop((0, off, SW, off + SH))
    pw, ph = SW + 2 * BEZ, SH + 2 * BEZ
    p = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=74, fill=(14, 10, 12, 255))
    ring = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(ring).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=74, outline=255, width=4)
    p.paste(gold_fill(pw, ph, vertical=False).convert("RGBA"), (0, 0), ring)
    m = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SH - 1], radius=60, fill=255)
    p.paste(screen, (BEZ, BEZ), m)
    return p


def build_app():
    dur = 18.0
    A1 = L("POV:", sans(60, 800), 380, gold=True)
    A2 = L("Deine Kamerarolle\nnach 30 Musicals", serif(92, 800), 590, gold=False, maxw=1000)
    A3 = L("Hunderte Fotos. Null Ordnung.\nUnd wer hat noch mal gespielt?", serif_i(54, 500), 880, gold=False,
           color=GOLD_LIGHT)
    B1 = L("Oder so:", serif_i(70, 500), 620, gold=False, color=GOLD_LIGHT)
    B2 = logo_layer(820, 110)
    scenes = [("profil.jpg", "Jedes Musical an einem Ort", "mit Cast, Platz & Lieblingsmoment", 4.6, 8.4, 0.0, 0.3),
              ("geplant.jpg", "Countdown bis zum Vorhang", "deine nächsten Shows im Blick", 8.4, 11.6, 0.0, 0.0),
              ("waslaeuft.jpg", "Was läuft wo?", "Spielplan & Fan-Tipps für D · A · CH", 11.6, 14.8, 0.0, 0.0)]
    titles = [(L(t, serif(70, 800), 250, maxw=980), L(s, serif_i(44, 500), 350, gold=False, maxw=980))
              for _, t, s, *_ in scenes]
    E1 = L("Schon über 1.000\nTheaterabende", serif(100, 800), 560)
    E2 = L("in der App festgehalten –\nnoch vor dem Start.", serif_i(56, 500), 800, gold=False)
    E3 = logo_layer(1020, 70)
    E4 = pill_layer("FOLG @MYCASTLITH", 1190, 38)
    cache = {}

    def f(t):
        if t < 3.0:
            img = BGD.copy()
            img = comp(img, A1, fade(t, 0.0, 2.95, .15, .3))
            img = comp(img, A2, fade(t, 0.0, 2.95, .15, .3))
            img = comp(img, A3, fade(t, 0.6, 2.95, .3, .3))
        elif t < 4.6:
            img = Image.alpha_composite(BGV, sparkle_layer(t, 3))
            img = comp(img, B1, fade(t, 3.0, 4.55, .25, .25))
            img = comp(img, B2, fade(t, 3.25, 4.55, .3, .25))
        elif t < 14.8:
            img = BGD.copy()
            for i, (fn, _, _, a, b, p0, p1) in enumerate(scenes):
                if a <= t < b:
                    v = fade(t, a, b, .3, .3)
                    k = ease((t - a) / .6)
                    pan = p0 + (p1 - p0) * ease((t - a - .8) / (b - a - 1.4)) if p1 > p0 else p0
                    key = (fn, round(pan, 3))
                    if key not in cache:
                        cache.clear()
                        cache[key] = phone(SHOTS + fn, pan)
                    ph = cache[key]
                    sc = 0.9 + 0.1 * k
                    p = ph.resize((int(ph.size[0] * sc), int(ph.size[1] * sc)), Image.LANCZOS)
                    x = (W - p.size[0]) // 2
                    y = int(470 + (1 - k) * 240 + 8 * math.sin(t * 1.5))
                    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    sm = Image.new("L", (W, H), 0)
                    ImageDraw.Draw(sm).rounded_rectangle([x + 10, y + 30, x + p.size[0] - 10, y + p.size[1] + 10],
                                                         radius=70, fill=int(170 * v))
                    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(34)))
                    img = Image.alpha_composite(img, sh)
                    img.alpha_composite(with_alpha(p, v), (x, y))
                    img = comp(img, titles[i][0], v)
                    img = comp(img, titles[i][1], fade(t, a + .2, b, .3, .3))
        else:
            img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 9)), 100)
            v = ease((t - 14.8) / .4)
            img = comp(img, E1, v)
            img = comp(img, E2, fade(t, 15.2, 99, .4, .1))
            img = comp(img, E3, fade(t, 15.6, 99, .4, .1))
            img = comp(img, E4, fade(t, 15.9, 99, .4, .1))
        return img
    return dur, f


# ------------------------------------------------------------------ QUIZ
QUIZ = [
    ("Ein Kronleuchter, ein unterirdischer See\nund ein Mann mit Maske", "Das Phantom der Oper"),
    ("Grüne Haut, ein Besen\nund eine Freundschaft gegen alle Regeln", "Wicked"),
    ("Ein Häftling mit der\nNummer 24601", "Les Misérables"),
    ("Rollschuhe, Lokomotiven\nund ein Rennen um die Liebe", "Starlight Express"),
    ("Ein Löwenjunges, ein Onkel mit\nfinsteren Plänen und viel Savanne", "Der König der Löwen"),
]


def build_quiz():
    hook = 2.4
    clue, ans = 2.6, 1.2
    rnd = clue + ans
    dur = hook + rnd * len(QUIZ) + 3.2
    H1 = L("MUSICAL-QUIZ", sans(54, 800), 470, gold=True)
    H2 = L("Erkennst du\nalle 5?", serif(130, 800), 700, gold=False)
    H3 = L("Nur echte Fans schaffen 5 von 5", serif_i(52, 500), 960, gold=False, color=GOLD_LIGHT)
    Q = []
    for i, (c, a) in enumerate(QUIZ):
        Q.append((L(f"{i + 1} / {len(QUIZ)}", sans(44, 700), 360, gold=True),
                  L(c, serif(62, 800), 680, gold=False, maxw=1000),
                  L(a, serif(96, 800), 1060, gold=True, maxw=960)))
    E1 = L("Wie viele hattest du?", serif(96, 800), 560)
    E2 = L("Schreib deine Punktzahl\nin die Kommentare!", serif_i(60, 500), 800, gold=False)
    E3 = pill_layer("TEILEN MIT DEINER MUSICAL-CREW", 1060, 32)
    E4 = logo_layer(1250, 60)

    def f(t):
        if t < hook:
            img = Image.alpha_composite(BGV, sparkle_layer(t, 4))
            img = dim(img, 60)
            img = comp(img, H1, fade(t, 0, hook - .05, .1, .25))
            img = comp(img, H2, fade(t, 0, hook - .05, .1, .25))
            img = comp(img, H3, fade(t, .5, hook - .05, .3, .25))
            return img
        tt = t - hook
        i = int(tt // rnd)
        if i < len(QUIZ):
            lt = tt - i * rnd
            img = BGD.copy()
            num, cl, an = Q[i]
            img = comp(img, num, fade(lt, 0, rnd - .02, .2, .2))
            img = comp(img, cl, fade(lt, 0, rnd - .02, .2, .2))
            d = ImageDraw.Draw(img)
            # Countdown-Balken
            if lt < clue:
                k = 1 - lt / clue
                x0, x1, y = 190, 890, 960
                d.rounded_rectangle([x0, y, x1, y + 14], radius=7, fill=(60, 20, 28, 255))
                d.rounded_rectangle([x0, y, x0 + max(14, (x1 - x0) * k), y + 14], radius=7, fill=GOLD + (255,))
                n = str(int(math.ceil(clue - lt)))
                fnt = serif(110, 800)
                tw = d.textlength(n, font=fnt)
                d.text(((W - tw) / 2, 1020), n, font=fnt, fill=GOLD_LIGHT + (255,))
            else:
                v = ease((lt - clue) / .25)
                img = comp(img, an, v)
                img = Image.alpha_composite(img, with_alpha(sparkle_layer(t, 20 + i), v * .7))
            return img
        img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 9)), 100)
        a = hook + rnd * len(QUIZ)
        img = comp(img, E1, ease((t - a) / .4))
        img = comp(img, E2, fade(t, a + .3, 99, .4, .1))
        img = comp(img, E3, fade(t, a + .7, 99, .4, .1))
        img = comp(img, E4, fade(t, a + .9, 99, .4, .1))
        return img
    return dur, f


# ------------------------------------------------------------------ WUNSCHZETTEL
WISH = [
    "Tickets in Reihe 1.\n(Nicht hinter der Säule. Schon wieder.)",
    "Dass MEINE Lieblingsbesetzung\nan MEINEM Abend spielt",
    "Eine Pause ohne\nToilettenschlange",
    "Jemanden, der zum 5. Mal\nmit in dieselbe Show kommt",
]


def paper(w, h):
    p = Image.new("RGBA", (w, h), (246, 233, 205, 255))
    p = Image.blend(p, Image.effect_noise((w, h), 22).convert("RGBA"), .06)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=26, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(p, (0, 0), m)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([18, 18, w - 19, h - 19], radius=18, outline=GOLD_DARK + (255,), width=2)
    return out


def build_wunschzettel():
    dur = 17.0
    PW, PH, PX, PY = 940, 1200, 70, 400
    PAPER = paper(PW, PH)
    INKC = (90, 14, 30, 255)
    H1 = L("Mein Wunschzettel\nals Musicalfan", serif(92, 800), 220, gold=True)
    E1 = L("Was steht auf deinem?", serif(92, 800), 600)
    E2 = L("Schreib's in die Kommentare –\nund markier deine Musical-Begleitung!", serif_i(52, 500), 820, gold=False)
    E3 = logo_layer(1080, 64)
    times = [2.2, 4.4, 6.6, 8.6]

    def draw_paper(t):
        p = PAPER.copy()
        d = ImageDraw.Draw(p)
        d.text((70, 60), "Lieber Weihnachtsmann,", font=serif_i(68, 600), fill=INKC)
        d.text((70, 160), "ich war dieses Jahr sehr brav im Theater.", font=serif_i(40, 500), fill=(110, 70, 40, 255))
        d.text((70, 212), "Ich wünsche mir:", font=serif_i(40, 500), fill=(110, 70, 40, 255))
        y = 320
        for i, w in enumerate(WISH):
            a = ease((t - times[i]) / .5)
            if a <= 0:
                break
            col = INKC[:3] + (int(255 * a),)
            star(d, 92, y + 30, 18, GOLD_DARK + (int(255 * a),))
            for j, line in enumerate(w.split("\n")):
                d.text((135, y + j * 62), line, font=serif(48, 700) if j == 0 else serif_i(42, 500), fill=col)
            y += 62 * len(w.split("\n")) + 44
        if t > 10.6:
            a = ease((t - 10.6) / .5)
            d.text((70, PH - 175), "PS: Mein Konto wünscht sich nichts.", font=serif_i(44, 600),
                   fill=INKC[:3] + (int(255 * a),))
            d.text((70, PH - 118), "Es weint leise.", font=serif_i(44, 600), fill=INKC[:3] + (int(255 * a),))
        return p

    def f(t):
        if t < 13.4:
            img = Image.alpha_composite(BGV, sparkle_layer(t, 5))
            img = dim(img, 50)
            k = ease(t / .7)
            p = draw_paper(t)
            p = p.rotate(-1.5 + .6 * math.sin(t * .9), resample=Image.BICUBIC, expand=True)
            y = int(PY + (1 - k) * 600)
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sm = Image.new("L", (W, H), 0)
            ImageDraw.Draw(sm).rounded_rectangle([PX + 10, y + 30, PX + PW - 10, y + PH + 20], radius=30,
                                                 fill=int(160 * k))
            sh.putalpha(sm.filter(ImageFilter.GaussianBlur(30)))
            img = Image.alpha_composite(img, sh)
            img.alpha_composite(with_alpha(p, k), (PX - (p.size[0] - PW) // 2, y))
            img = comp(img, H1, fade(t, 0, 13.35, .1, .3))
            return img
        img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 9)), 100)
        img = comp(img, E1, ease((t - 13.4) / .4))
        img = comp(img, E2, fade(t, 13.7, 99, .4, .1))
        img = comp(img, E3, fade(t, 14.0, 99, .4, .1))
        return img
    return dur, f


# ------------------------------------------------------------------ MUSICAL-TYP (Stopp das Video)
TYPES = [
    ("Die Taschentuch-Fraktion", "weint schon bei der Ouvertüre"),
    ("Der Cast-Zettel-Profi", "fotografiert zuerst die Besetzungstafel"),
    ("Die Standing-Ovation-Starterin", "steht als Erste – immer"),
    ("Der Pausen-Sprinter", "als Erster an der Bar"),
    ("Die Stage-Door-Legende", "wartet bei jedem Wetter"),
    ("Der Programmheft-Sammler", "hat sie alle. Chronologisch."),
    ("Die Wiederholungstäterin", "„Nur noch einmal.“ (Zum 12. Mal.)"),
    ("Der Leise-Mitsinger", "kann jeden Text. Leider."),
]


def type_card(i):
    w, h = 900, 620
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = stage_dark(w, h, seed=700 + i).convert("RGBA")
    base = Image.alpha_composite(base, Image.new("RGBA", (w, h), (90, 8, 22, 110)))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=40, fill=255)
    c.paste(base, (0, 0), m)
    ring = Image.new("L", (w, h), 0)
    rd = ImageDraw.Draw(ring)
    rd.rounded_rectangle([0, 0, w - 1, h - 1], radius=40, outline=255, width=10)
    rd.rounded_rectangle([24, 24, w - 25, h - 25], radius=26, outline=255, width=2)
    c.paste(gold_fill(w, h, vertical=False).convert("RGBA"), (0, 0), ring)
    from brand import _spaced_on
    _spaced_on(c, f"TYP {i + 1:02d}", sans(30, 700), 100, GOLD, 8)
    t, s = TYPES[i]
    tmp = Image.new("RGB", (w, h))
    text_block(tmp, t, serif(68, 800), cy=290, maxw=720, color=(255, 255, 255), shadow=False)
    c.paste(gold_fill(w, h).convert("RGBA"), (0, 0), tmp.convert("L"))
    tmp = Image.new("RGB", (w, h))
    text_block(tmp, s, serif_i(46, 500), cy=480, maxw=780, color=(255, 255, 255), shadow=False)
    c.paste(CREAM + (255,), (0, 0), tmp.convert("L"))
    return c


def build_typ():
    hook = 2.6
    step = 0.4
    n_show = 22
    dur = hook + step * n_show + 3.4
    CARDS = [type_card(i) for i in range(len(TYPES))]
    H1 = L("STOPP DAS VIDEO!", sans(62, 800), 470, gold=True)
    H2 = L("Das ist dein\nMusical-Typ\nim Publikum", serif(110, 800), 760, gold=False)
    T1 = L("STOPP!", sans(56, 800), 360, gold=True)
    T2 = L("Halt den Finger drauf", serif_i(48, 500), 1340, gold=False, color=GOLD_LIGHT)
    E1 = L("Welchen hast du erwischt?", serif(84, 800), 560)
    E2 = L("Passt er? Schreib deinen Typ in die\nKommentare & markier deine Begleitung!", serif_i(48, 500), 790,
           gold=False, maxw=980)
    E3 = logo_layer(1060, 64)
    rng = random.Random(5)
    order = []
    while len(order) < n_show:
        k = rng.randrange(len(TYPES))
        if not order or order[-1] != k:
            order.append(k)

    def f(t):
        if t < hook:
            img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 2)), 60)
            img = comp(img, H1, fade(t, 0, hook - .05, .1, .25))
            img = comp(img, H2, fade(t, 0, hook - .05, .1, .25))
            return img
        tt = t - hook
        i = int(tt // step)
        if i < n_show:
            img = BGD.copy()
            img = comp(img, T1, 1)
            img = comp(img, T2, 1)
            c = CARDS[order[i]]
            lt = (tt - i * step) / step
            sc = 0.96 + 0.04 * ease(lt / .3)
            cc = c.resize((int(c.size[0] * sc), int(c.size[1] * sc)), Image.LANCZOS)
            img.alpha_composite(cc, ((W - cc.size[0]) // 2, 520 + (c.size[1] - cc.size[1]) // 2))
            return img
        a = hook + step * n_show
        img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 9)), 100)
        img = comp(img, E1, ease((t - a) / .4))
        img = comp(img, E2, fade(t, a + .3, 99, .4, .1))
        img = comp(img, E3, fade(t, a + .6, 99, .4, .1))
        return img
    return dur, f


# ------------------------------------------------------------------ VORHANG (Gänsehaut)
def build_vorhang():
    dur = 16.0
    CUR = velvet(W // 2 + 40, H, seed=611, spot=False).convert("RGBA")
    SPOT = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sm).polygon([(W / 2 - 90, 0), (W / 2 + 90, 0), (W / 2 + 430, H * .82), (W / 2 - 430, H * .82)],
                               fill=60)
    ImageDraw.Draw(sm).ellipse([W / 2 - 430, H * .78, W / 2 + 430, H * .86], fill=90)
    SPOT.paste((255, 236, 190, 255), (0, 0), sm.filter(ImageFilter.GaussianBlur(40)))
    T = [(L("Der letzte Ton.", serif(104, 800), 600), 0.0, 3.0),
         (L("Applaus. Gänsehaut.\nNoch eine Verbeugung.", serif(80, 800), 600, gold=False), 3.0, 6.2),
         (L("Und du willst einfach\nnoch nicht gehen.", serif(84, 800), 600), 6.2, 9.6)]
    C1 = L("Der Vorhang fällt.\nDas Gefühl bleibt.", serif(92, 800), 640, gold=False)
    C2 = L("Halte es fest.", serif_i(70, 500), 880, gold=True)
    E1 = logo_layer(600, 90)
    E2 = L("Schick das deiner\nMusical-Begleitung", serif(74, 800), 880, gold=False)
    E3 = pill_layer("FOLG @MYCASTLITH", 1110, 36)

    def f(t):
        img = BGD.copy()
        pulse = 0.75 + 0.25 * math.sin(t * 2.2)
        img = Image.alpha_composite(img, with_alpha(SPOT, pulse))
        img = Image.alpha_composite(img, sparkle_layer(t, 7))
        for lay, a, b in T:
            img = comp(img, lay, fade(t, a, b, .2 if a == 0 else .4, .4))
        # Vorhang schließt 9.2–10.8
        if t >= 9.2:
            k = ease((t - 9.2) / 1.6)
            cw = CUR.size[0]
            img.alpha_composite(CUR, (int(-cw + k * cw), 0))
            img.alpha_composite(CUR.transpose(Image.FLIP_LEFT_RIGHT), (int(W - k * cw), 0))
            if t < 13.0:
                img = comp(img, C1, fade(t, 10.6, 13.0, .4, .3))
                img = comp(img, C2, fade(t, 11.2, 13.0, .4, .3))
            else:
                img = dim(img, int(120 * ease((t - 13.0) / .4)))
                v = ease((t - 13.0) / .4)
                img = comp(img, E1, v)
                img = comp(img, E2, fade(t, 13.3, 99, .4, .1))
                img = comp(img, E3, fade(t, 13.6, 99, .4, .1))
        return img
    return dur, f


# ------------------------------------------------------------------ GESCHENKE
GIFTS = [
    ("5", "Ein Tagebuch für alle Theaterabende", "damit kein Abend verloren geht\n(Psst: MyCastLith – Link in Bio)"),
    ("4", "Ein Rahmen für Ticket & Programmheft", "der schönste Abend als Wandbild"),
    ("3", "Das Cast-Album auf Vinyl", "Lieblingsshow zum Auflegen"),
    ("2", "Ein Musical-Wochenende", "Bahn, Hotel & Show in einer anderen Stadt"),
    ("1", "Zwei Tickets", "Gemeinsame Zeit schlägt jedes Paket"),
]


def build_geschenke():
    hook = 2.6
    per = 2.9
    dur = hook + per * len(GIFTS) + 3.2
    H1 = L("5 Geschenke für\nMusicalfans", serif(108, 800), 600, gold=True)
    H2 = L("die WIRKLICH ankommen", serif_i(62, 500), 860, gold=False)
    H3 = pill_layer("JETZT SPEICHERN", 1030, 36)
    G = [(L(n, serif(320, 800), 560), L(ti, serif(80, 800), 930, gold=False, maxw=940),
          L(s, serif_i(46, 500), 1140, gold=False, color=GOLD_LIGHT, maxw=940)) for n, ti, s in GIFTS]
    E1 = L("Speichern & an den\nWeihnachtsmann weiterleiten", serif(76, 800), 600)
    E2 = L("Was wünschst du dir? Kommentar!", serif_i(52, 500), 840, gold=False)
    E3 = logo_layer(1060, 64)

    def f(t):
        if t < hook:
            img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 1)), 50)
            img = comp(img, H1, fade(t, 0, hook - .05, .1, .25))
            img = comp(img, H2, fade(t, .3, hook - .05, .25, .25))
            img = comp(img, H3, fade(t, .7, hook - .05, .25, .25))
            return img
        i = int((t - hook) // per)
        if i < len(GIFTS):
            a = hook + i * per
            img = Image.alpha_composite(BGD, sparkle_layer(t, 30 + i))
            v = fade(t, a, a + per - .02, .2, .2)
            k = ease((t - a) / .4)
            n, ti, s = G[i]
            nn = n.resize((W, H)) if False else n
            img = comp(img, nn, v * k)
            img = comp(img, ti, fade(t, a + .15, a + per - .02, .25, .2))
            img = comp(img, s, fade(t, a + .35, a + per - .02, .25, .2))
            return img
        a = hook + per * len(GIFTS)
        img = dim(Image.alpha_composite(BGV, sparkle_layer(t, 9)), 100)
        img = comp(img, E1, ease((t - a) / .4))
        img = comp(img, E2, fade(t, a + .3, 99, .4, .1))
        img = comp(img, E3, fade(t, a + .6, 99, .4, .1))
        return img
    return dur, f


BUILD = {"app": build_app, "quiz": build_quiz, "wunschzettel": build_wunschzettel, "typ": build_typ,
         "vorhang": build_vorhang, "geschenke": build_geschenke}
OUTNAME = {"app": "17_app-kamerarolle_reel.mp4", "quiz": "18_musical-quiz_reel.mp4",
           "wunschzettel": "19_wunschzettel_reel.mp4", "typ": "20_stopp-musical-typ_reel.mp4",
           "vorhang": "21_vorhang-gaensehaut_reel.mp4", "geschenke": "22_geschenkideen_reel.mp4"}

if __name__ == "__main__":
    name = sys.argv[1]
    dur, fr = BUILD[name]()
    if len(sys.argv) > 2:
        ts = [float(x) for x in sys.argv[2:]]
        ims = [fr(t).convert("RGB").resize((360, 640)) for t in ts]
        S = Image.new("RGB", (len(ims) * 370 + 10, 660), "white")
        for i, im in enumerate(ims):
            S.paste(im, (10 + i * 370, 10))
        S.save(f"/tmp/claude-0/s_{name}.jpg")
        print("dur", dur)
    else:
        FR = f"/tmp/claude-0/frames_{name}/"
        shutil.rmtree(FR, ignore_errors=True)
        os.makedirs(FR)
        for i in range(int(dur * FPS)):
            fr(i / FPS).convert("RGB").save(f"{FR}{i:04d}.jpg", quality=92)
        out = ROOT + "/reels/" + OUTNAME[name]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", FR + "%04d.jpg",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
        shutil.rmtree(FR, ignore_errors=True)
        print("ok", out, dur)
