"""Reels KW 51 (16.–22.12.2026). Aufruf:
  python3 reel7.py NAME            -> rendert reels/NAME.mp4
  python3 reel7.py NAME t1 t2 ...  -> Vorschau-Kontaktbogen nach /tmp/claude-0/s_NAME.jpg
NAME: planer | phasen | tasche | aberglaube | sitznachbarn | foyer | jahr
"""
import os, sys, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter
from brand import *
from reel import with_alpha, fade, ease, sparkle_layer, W, H, FPS
from reel6 import L, logo_layer, pill_layer, comp, dim, phone, paper, BGV, BGD, SHOTS, ROOT

BGV2 = velvet(W, H, seed=701).convert("RGBA")
BGD2 = stage_dark(W, H, seed=702).convert("RGBA")


def end_card(t, a, lays):
    img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 9)), 100)
    for i, lay in enumerate(lays):
        img = comp(img, lay, ease((t - a - .3 * i) / .4))
    return img


def phone_scene(img, t, scenes, titles, cache, y0=470):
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
            y = int(y0 + (1 - k) * 240 + 8 * math.sin(t * 1.5))
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sm = Image.new("L", (W, H), 0)
            ImageDraw.Draw(sm).rounded_rectangle([x + 10, y + 30, x + p.size[0] - 10, y + p.size[1] + 10],
                                                 radius=70, fill=int(170 * v))
            sh.putalpha(sm.filter(ImageFilter.GaussianBlur(34)))
            img = Image.alpha_composite(img, sh)
            img.alpha_composite(with_alpha(p, v), (x, y))
            img = comp(img, titles[i][0], v)
            img = comp(img, titles[i][1], fade(t, a + .2, b, .3, .3))
    return img


def mk_titles(scenes):
    return [(L(t, serif(70, 800), 250, maxw=980), L(s, serif_i(44, 500), 350, gold=False, maxw=980))
            for _, t, s, *_ in scenes]


# ------------------------------------------------------------------ PLANER (App, 4 Screens)
def build_planer():
    A1 = L("POV:", sans(60, 800), 420)
    A2 = L("Du planst dein\nMusical-Jahr 2027", serif(98, 800), 630, gold=False, maxw=1000)
    A3 = L("… und verpasst diesmal nichts.", serif_i(56, 500), 860, gold=False, color=GOLD_LIGHT)
    sc = [("waslaeuft.jpg", "Was läuft wo?", "Spielplan & Fan-Tipps für D · A · CH", 2.8, 6.0, 0, 0),
          ("geplant.jpg", "Countdown bis zum Vorhang", "jeden Tag ein bisschen mehr Vorfreude", 6.0, 9.2, 0, 0),
          ("profil.jpg", "Dein Jahr in Zahlen", "alle Shows & dein Jahresrückblick", 9.2, 12.6, 0, .35),
          ("foyer_blur.jpg", "Fans wie du", "mit denselben Lieblingsshows", 12.6, 15.6, 0, 0)]
    ti = mk_titles(sc)
    E = [L("Über 1.600\nTheaterabende", serif(104, 800), 540),
         L("schon in MyCastLith festgehalten", serif_i(54, 500), 770, gold=False),
         logo_layer(960, 70), pill_layer("FOLG @MYCASTLITH", 1140, 38)]
    cache = {}

    def f(t):
        if t < 2.8:
            img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 2)), 60)
            img = comp(img, A1, fade(t, 0, 2.75, .1, .25))
            img = comp(img, A2, fade(t, 0, 2.75, .1, .25))
            return comp(img, A3, fade(t, .5, 2.75, .3, .25))
        if t < 15.6:
            return phone_scene(BGD2.copy(), t, sc, ti, cache)
        return end_card(t, 15.6, E)
    return 19.6, f


# ------------------------------------------------------------------ Liste mit großen Nummern
def build_numbered(hook, items, end, label=None, per=2.8, hook_d=2.7, seed=40):
    H1 = L(hook[0], serif(96, 800), 560, maxw=1000)
    H2 = L(hook[1], serif_i(58, 500), 900, gold=False)
    G = []
    for n, ti, s in items:
        G.append((L(label + " " + n if label else n, sans(64, 800) if label else serif(300, 800),
                    520 if label else 560),
                  L(ti, serif(92 if label else 82, 800), 760 if label else 930, gold=False, maxw=1000),
                  L(s, serif_i(50, 500), 990 if label else 1150, gold=False, color=GOLD_LIGHT, maxw=940)))
    dur = hook_d + per * len(items) + 3.4

    def f(t):
        if t < hook_d:
            img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 1)), 50)
            img = comp(img, H1, fade(t, 0, hook_d - .05, .1, .25))
            return comp(img, H2, fade(t, .35, hook_d - .05, .25, .25))
        i = int((t - hook_d) // per)
        if i < len(items):
            a = hook_d + i * per
            img = Image.alpha_composite(BGD2, sparkle_layer(t, seed + i))
            n, ti, s = G[i]
            img = comp(img, n, fade(t, a, a + per - .02, .2, .2) * ease((t - a) / .35))
            img = comp(img, ti, fade(t, a + .15, a + per - .02, .25, .2))
            return comp(img, s, fade(t, a + .4, a + per - .02, .25, .2))
        return end_card(t, hook_d + per * len(items), end)
    return dur, f


def build_phasen():
    items = [("1", "Euphorie", "Ich habe Kunst gesehen.\nIch bin ein neuer Mensch."),
             ("2", "Cast-Album in Dauerschleife", "Heimweg. Zähneputzen. Im Traum."),
             ("3", "Recherche-Modus", "Wer war das Cover?\nWo spielt die Besetzung als Nächstes?"),
             ("4", "Die große Leere", "Der Alltag fühlt sich an\nwie eine Show ohne Orchester."),
             ("5", "Die Lösung", "Nächstes Ticket kaufen.")]
    end = [L("In welcher Phase\nbist du gerade?", serif(96, 800), 560),
           L("Kommentier die Nummer –\nund schick's deiner Musical-Crew!", serif_i(54, 500), 880, gold=False),
           logo_layer(1110, 64)]
    return build_numbered(("Die 5 Phasen\nnach einem Musical", "Phase 4 kennt jede:r …"), items, end,
                          label="PHASE", per=2.8)


def build_sitznachbarn():
    items = [("5", "Der Bonbon-Knisterer", "Ganz langsam auspacken\nmacht es nicht leiser."),
             ("4", "Die Handy-Leuchte", "„Nur kurz die Uhrzeit.“\nMit voller Helligkeit."),
             ("3", "Der Kommentator", "„Gestern war's besser.“\nMitten in der Szene."),
             ("2", "Die Turmfrisur", "Direkt vor dir.\nNatürlich."),
             ("1", "Der Mitsänger", "Bei DEINEM Lieblingssong.\nLaut. Und schief.")]
    end = [L("Wer nervt dich\nam meisten?", serif(100, 800), 560),
           L("Markier jemanden, der Platz 1 ist!", serif_i(54, 500), 800, gold=False),
           logo_layer(1040, 64)]
    return build_numbered(("Die 5 schlimmsten\nSitznachbarn\nim Theater", "Platz 1 tut weh."), items, end,
                          per=2.8, seed=50)


# ------------------------------------------------------------------ PACKLISTE (Papier + Haken)
PACK = [("Ticket", "+ Screenshot als Backup"),
        ("Taschentücher", "mehr als du denkst"),
        ("Powerbank", "für Fotos & die Stage Door"),
        ("Strickjacke", "manche Säle sind kalt"),
        ("Kleine Tasche", "passt unter den Sitz"),
        ("Wasser & Lutschbonbon", "aber bitte VOR der Show auspacken")]


def build_tasche():
    dur = 18.0
    PW, PH, PX, PY = 940, 1180, 70, 470
    PAPER = paper(PW, PH)
    INKC = (90, 14, 30)
    H1 = L("Packliste für\nden Theaterabend", serif(92, 800), 230)
    S1 = pill_layer("JETZT SPEICHERN", 400, 34)
    times = [1.6, 3.2, 4.8, 6.4, 8.0, 9.6]
    E = [L("Speicher dir\ndie Liste!", serif(96, 800), 540),
         L("Was fehlt noch?\nSchreib's in die Kommentare!", serif_i(56, 500), 850,
           gold=False),
         logo_layer(1090, 64)]

    def draw_paper(t):
        p = PAPER.copy()
        d = ImageDraw.Draw(p)
        d.text((70, 60), "Nicht vergessen:", font=serif_i(70, 600), fill=INKC + (255,))
        y = 200
        for i, (a, b) in enumerate(PACK):
            k = ease((t - times[i]) / .45)
            # Kästchen immer sichtbar
            d.rounded_rectangle([70, y + 6, 122, y + 58], radius=10, outline=GOLD_DARK + (255,), width=4)
            d.text((150, y - 4), a, font=serif(54, 800), fill=INKC + (120 + int(135 * k),))
            if k > 0:
                al = int(255 * k)
                d.line([(80, y + 32), (96, y + 50), (132, y + 2)], fill=(170, 30, 40, al), width=9)
                d.text((150, y + 64), b, font=serif_i(40, 500), fill=(110, 70, 40, al))
            y += 158
        return p

    def f(t):
        if t < 13.4:
            img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 5)), 50)
            k = ease(t / .6)
            p = draw_paper(t).rotate(1.2 + .5 * math.sin(t * .9), resample=Image.BICUBIC, expand=True)
            y = int(PY + (1 - k) * 600)
            img.alpha_composite(with_alpha(p, k), (PX - (p.size[0] - PW) // 2, y))
            img = comp(img, H1, fade(t, 0, 13.35, .1, .3))
            return comp(img, S1, fade(t, 0.6, 13.35, .3, .3))
        return end_card(t, 13.4, E)
    return dur, f


# ------------------------------------------------------------------ ABERGLAUBE (Echt oder erfunden?)
AB = [("Auf der Bühne\nwird nicht gepfiffen.", True, "Früher verständigten sich\nBühnenarbeiter mit Pfiffen."),
      ("Vor der Premiere wünscht\nman „Viel Glück!“", False, "Man sagt „Toi, toi, toi“ –\nund bedankt sich nicht."),
      ("Geht die Generalprobe schief,\nwird die Premiere gut.", True, "Einer der liebsten\nTheater-Glaubenssätze."),
      ("Wer vorher ins Programmheft\nschaut, bringt Pech.", False, "Lies ruhig!\n(Und fotografier die Besetzung.)")]


def build_aberglaube():
    hook, clue, ans = 2.6, 2.6, 2.0
    rnd = clue + ans
    dur = hook + rnd * len(AB) + 3.4
    H1 = L("THEATER-ABERGLAUBE", sans(52, 800), 470)
    H2 = L("Echt oder\nerfunden?", serif(130, 800), 700, gold=False)
    H3 = L("Rate mit – die Auflösung kommt!", serif_i(52, 500), 960, gold=False, color=GOLD_LIGHT)
    Q = []
    for i, (s, ok, ex) in enumerate(AB):
        Q.append((L(f"{i + 1} / {len(AB)}", sans(44, 700), 360),
                  L(s, serif(66, 800), 640, gold=False, maxw=1000),
                  L("ECHT ODER ERFUNDEN?", sans(40, 700), 880, gold=False, color=GOLD_LIGHT),
                  pill_layer("ECHT" if ok else "ERFUNDEN", 1010, 52),
                  L(ex, serif_i(52, 500), 1220, gold=False, color=CREAM, maxw=980)))
    E = [L("Wie viele hattest\ndu richtig?", serif(96, 800), 560),
         L("Punktzahl in die Kommentare –\nund welchen Aberglauben kennst du?", serif_i(52, 500), 810,
           gold=False),
         logo_layer(1060, 64)]

    def f(t):
        if t < hook:
            img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 4)), 60)
            img = comp(img, H1, fade(t, 0, hook - .05, .1, .25))
            img = comp(img, H2, fade(t, 0, hook - .05, .1, .25))
            return comp(img, H3, fade(t, .5, hook - .05, .3, .25))
        tt = t - hook
        i = int(tt // rnd)
        if i < len(AB):
            lt = tt - i * rnd
            img = BGD2.copy()
            num, st, q, an, ex = Q[i]
            img = comp(img, num, fade(lt, 0, rnd - .02, .2, .2))
            img = comp(img, st, fade(lt, 0, rnd - .02, .2, .2))
            if lt < clue:
                img = comp(img, q, fade(lt, .2, clue, .2, .15))
                d = ImageDraw.Draw(img)
                k = 1 - lt / clue
                x0, x1, y = 190, 890, 960
                d.rounded_rectangle([x0, y, x1, y + 14], radius=7, fill=(60, 20, 28, 255))
                d.rounded_rectangle([x0, y, x0 + max(14, (x1 - x0) * k), y + 14], radius=7, fill=GOLD + (255,))
            else:
                v = ease((lt - clue) / .25)
                img = comp(img, an, v)
                img = comp(img, ex, ease((lt - clue - .2) / .3))
                img = Image.alpha_composite(img, with_alpha(sparkle_layer(t, 20 + i), v * .6))
            return img
        return end_card(t, hook + rnd * len(AB), E)
    return dur, f


# ------------------------------------------------------------------ FOYER (App)
def build_foyer():
    A1 = L("Niemand versteht,\nwarum du 13× dieselbe\nShow siehst?", serif(88, 800), 620, gold=False, maxw=1000)
    A2 = L("Doch. Diese Leute schon.", serif_i(62, 500), 920, gold=True)
    sc = [("profil.jpg", "13× – und stolz drauf", "deine Shows, deine Rekorde", 3.0, 7.2, 0, .35),
          ("foyer_blur.jpg", "Dein Foyer", "Fans mit denselben Lieblingsshows", 7.2, 11.6, 0, 0)]
    ti = mk_titles(sc)
    E = [L("Finde deine Musical-\nSeelenverwandten", serif(84, 800), 560, maxw=1000),
         L("Markier die Person, mit der\ndu am meisten Shows teilst!", serif_i(52, 500), 800, gold=False),
         logo_layer(1030, 64), pill_layer("FOLG @MYCASTLITH", 1190, 36)]
    cache = {}

    def f(t):
        if t < 3.0:
            img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 3)), 60)
            img = comp(img, A1, fade(t, 0, 2.95, .1, .25))
            return comp(img, A2, fade(t, 1.0, 2.95, .3, .25))
        if t < 11.6:
            return phone_scene(BGD2.copy(), t, sc, ti, cache)
        return end_card(t, 11.6, E)
    return 15.6, f


# ------------------------------------------------------------------ #MeinMusicalJahr (Lückentext)
JAHR = ["Erste Show 2026:", "Größte Gänsehaut:", "Bester Cast:", "So oft im Theater:", "2027 unbedingt:"]


def build_jahr():
    dur = 17.0
    PW, PH, PX, PY = 940, 1080, 70, 470
    PAPER = paper(PW, PH)
    INKC = (90, 14, 30)
    H1 = L("#MeinMusicalJahr", sans(54, 800), 230)
    H2 = L("Füll es aus!", serif(96, 800), 350, gold=False)
    times = [1.4, 2.9, 4.4, 5.9, 7.4]

    def draw_paper(t):
        p = PAPER.copy()
        d = ImageDraw.Draw(p)
        d.text((70, 60), "Mein Musical-Jahr 2026", font=serif_i(66, 600), fill=INKC + (255,))
        y = 220
        for i, s in enumerate(JAHR):
            k = ease((t - times[i]) / .45)
            if k <= 0:
                break
            al = int(255 * k)
            d.text((70, y), s, font=serif(52, 800), fill=INKC + (al,))
            # Linie „wird geschrieben“
            ln = int(800 * ease((t - times[i] - .2) / .6))
            if ln > 0:
                d.line([(70, y + 120), (70 + ln, y + 120)], fill=GOLD_DARK + (al,), width=4)
            y += 165
        return p

    E = [L("Kopier's in die Kommentare\n& füll es aus!", serif(74, 800), 560, maxw=1020),
         L("Oder teil es in deiner Story\nmit #MeinMusicalJahr", serif_i(54, 500), 830, gold=False),
         logo_layer(1050, 64)]

    def f(t):
        if t < 12.6:
            img = dim(Image.alpha_composite(BGV2, sparkle_layer(t, 6)), 50)
            k = ease(t / .6)
            p = draw_paper(t).rotate(-1.0 + .5 * math.sin(t * .8), resample=Image.BICUBIC, expand=True)
            y = int(PY + (1 - k) * 600)
            img.alpha_composite(with_alpha(p, k), (PX - (p.size[0] - PW) // 2, y))
            img = comp(img, H1, fade(t, 0, 12.55, .1, .3))
            return comp(img, H2, fade(t, 0, 12.55, .1, .3))
        return end_card(t, 12.6, E)
    return dur, f


BUILD = {"planer": build_planer, "phasen": build_phasen, "tasche": build_tasche, "aberglaube": build_aberglaube,
         "sitznachbarn": build_sitznachbarn, "foyer": build_foyer, "jahr": build_jahr}
OUTNAME = {"planer": "23_app-musicaljahr-2027_reel.mp4", "phasen": "24_5-phasen-nach-musical_reel.mp4",
           "tasche": "25_packliste-theaterabend_reel.mp4", "aberglaube": "26_theater-aberglaube_reel.mp4",
           "sitznachbarn": "27_schlimmste-sitznachbarn_reel.mp4", "foyer": "28_app-foyer-seelenverwandte_reel.mp4",
           "jahr": "29_mein-musicaljahr-lueckentext_reel.mp4"}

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
