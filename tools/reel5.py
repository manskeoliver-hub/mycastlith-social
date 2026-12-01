"""„Wow, das will ich haben“-Reel mit echten App-Screens + Silberne Freikarte – ca. 26 Sek."""
import os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFilter
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS

DUR = 26.0
BGV = velvet(W, H, seed=401).convert("RGBA")
BGD = stage_dark(W, H, seed=402).convert("RGBA")
FK = Image.open(os.path.dirname(os.path.abspath(__file__)) + "/silberne_freikarte.png").convert("RGBA")
SW, SH = 540, 1104  # Bildschirm im Handy
BEZ = 16


def phone(path, pan=0.0):
    """Handy-Mockup (RGBA) mit Screenshot; pan 0..1 scrollt nach unten."""
    shot = Image.open(path).convert("RGB")
    sc = SW / shot.size[0]
    full = shot.resize((SW, int(shot.size[1] * sc)), Image.LANCZOS)
    off = int((full.size[1] - SH) * pan) if full.size[1] > SH else 0
    screen = full.crop((0, off, SW, off + SH))
    pw, ph = SW + 2 * BEZ, SH + 2 * BEZ
    ph_img = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph_img)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=74, fill=(14, 10, 12, 255))
    ring = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(ring).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=74, outline=255, width=4)
    ph_img.paste(gold_fill(pw, ph, vertical=False).convert("RGBA"), (0, 0), ring)
    m = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SH - 1], radius=60, fill=255)
    ph_img.paste(screen, (BEZ, BEZ), m)
    return ph_img


SHOTS = "" + os.path.dirname(os.path.abspath(__file__)) + "/shots/"
SCENES = [  # (Datei, Titel, Untertitel, Start, Ende, Pan-Start, Pan-Ende)
    ("geplant.jpg", "Vorfreude bis zum Vorhang", "Countdown zu deiner nächsten Show", 4.8, 8.4, 0.0, 0.0),
    ("waslaeuft.jpg", "Was läuft wo?", "Spielplan & Fan-Tipps für D · A · CH", 8.4, 12.0, 0.0, 0.0),
    ("profil.jpg", "Dein Musical-Leben", "Alle Shows & dein Jahresrückblick", 12.0, 15.8, 0.0, 0.35),
    ("foyer_blur.jpg", "Deine Seelenverwandten", "Fans mit den gleichen Shows wie du", 15.8, 19.6, 0.0, 0.0),
]
TITLES = [(text_layer(t, serif(74, 800), 250, maxw=960), text_layer(s, serif_i(46, 500), 360, gold=False, maxw=960))
          for _, t, s, *_ in SCENES]
PHONE_CACHE = {}

S1a = text_layer("Kennst du das?", serif(110, 800), 560)
S1b = text_layer("Tolle Show gesehen …\naber wer hat eigentlich gespielt?", serif_i(60, 500), 800, gold=False)
S2a = text_layer("Dafür gibt es jetzt", serif_i(60, 500), 600, gold=False, color=GOLD_LIGHT)


def logo_layer(cy, size):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    logo(im, cy, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(im.convert("RGBA"), (0, 0), im.convert("L").point(lambda v: 255 if v > 8 else 0))
    return lay


S2logo = logo_layer(800, 110)
S7a = text_layer("Heute hinter dem Türchen:", serif_i(58, 500), 330, gold=False, color=GOLD_LIGHT)
S7b = text_layer("Die Silberne\nFreikarte", serif(96, 800), 540, gold=False, color=(235, 238, 242))
S7c = text_layer("1 Jahr Logenplatz", sans(52, 700), 1300, gold=False, color=CREAM)
S8a = text_layer("Wie du gewinnst?", serif(96, 800), 520)
S8b = text_layer("Steht in der Beschreibung", serif_i(58, 500), 680, gold=False)
S8logo = logo_layer(900, 80)
VARIANT = os.environ.get("V", "store")
S8c = text_layer("Jetzt im App Store & bei Google Play" if VARIANT == "store" else "@mycastlith",
                 sans(44, 700), 1080, gold=False, color=GOLD_LIGHT)


def comp(img, lay, v):
    return Image.alpha_composite(img, with_alpha(lay, v)) if v > 0 else img


def frame_at(t):
    if t < 2.6:
        img = BGD.copy()
        img = comp(img, S1a, fade(t, 0.05, 2.5, .3, .3))
        img = comp(img, S1b, fade(t, 0.5, 2.5, .3, .3))
    elif t < 4.8:
        img = Image.alpha_composite(BGV, sparkle_layer(t, 3))
        img = comp(img, S2a, fade(t, 2.6, 4.7, .3, .3))
        img = comp(img, S2logo, fade(t, 2.9, 4.7, .4, .3))
    elif t < 19.6:
        img = BGD.copy()
        for i, (f, _, _, a, b, p0, p1) in enumerate(SCENES):
            if a <= t < b:
                v = fade(t, a, b, .35, .3)
                k = ease((t - a) / .7)
                pan = p0 + (p1 - p0) * ease((t - a - .8) / (b - a - 1.4)) if p1 > p0 else p0
                key = (f, round(pan, 3))
                if key not in PHONE_CACHE:
                    PHONE_CACHE.clear()
                    PHONE_CACHE[key] = phone(SHOTS + f, pan)
                ph = PHONE_CACHE[key]
                sc = 0.9 + 0.1 * k
                p = ph.resize((int(ph.size[0] * sc), int(ph.size[1] * sc)), Image.LANCZOS)
                x = (W - p.size[0]) // 2
                y = int(500 + (1 - k) * 260 + 8 * math.sin(t * 1.5))
                sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                smask = Image.new("L", (W, H), 0)
                ImageDraw.Draw(smask).rounded_rectangle([x + 10, y + 30, x + p.size[0] - 10, y + p.size[1] + 10],
                                                        radius=70, fill=int(170 * v))
                sh.putalpha(smask.filter(ImageFilter.GaussianBlur(34)))
                img = Image.alpha_composite(img, sh)
                img.alpha_composite(with_alpha(p, v), (x, y))
                img = comp(img, TITLES[i][0], v)
                img = comp(img, TITLES[i][1], fade(t, a + .2, b, .35, .3))
    elif t < 23.2:
        img = Image.alpha_composite(BGV, sparkle_layer(t, 6))
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (10, 2, 6, 70)))
        img = comp(img, S7a, fade(t, 19.6, 23.1, .3, .3))
        img = comp(img, S7b, fade(t, 19.9, 23.1, .3, .3))
        k = ease((t - 20.2) / .8)
        if k > 0:
            sc = 0.75 + 0.25 * k
            f = FK.resize((int(FK.size[0] * sc), int(FK.size[1] * sc)), Image.LANCZOS)
            f = f.rotate(-3 * (1 - k) + 1.2 * math.sin(t * 1.4), resample=Image.BICUBIC, expand=True)
            img.alpha_composite(with_alpha(f, min(k, fade(t, 20.2, 23.1, .3, .3))),
                                ((W - f.size[0]) // 2, 760 + (FK.size[1] - f.size[1]) // 2))
        img = comp(img, S7c, fade(t, 20.8, 23.1, .3, .3))
    else:
        img = Image.alpha_composite(BGV, sparkle_layer(t, 9))
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (12, 2, 6, 110)))
        v = ease((t - 23.2) / .4)
        for lay in (S8a, S8b, S8logo, S8c):
            img = comp(img, lay, v)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1:]]
        ims = [frame_at(t).resize((270, 480)) for t in ts]
        S = Image.new("RGB", (len(ims) * 280 + 10, 500), "white")
        for i, im in enumerate(ims):
            S.paste(im, (10 + i * 280, 10))
        S.save("/tmp/s_reel5.jpg")
    else:
        FR = f"/tmp/frames5_{VARIANT}/"
        os.makedirs(FR, exist_ok=True)
        for i in range(int(DUR * FPS)):
            frame_at(i / FPS).save(f"{FR}{i:04d}.jpg", quality=92)
        name = "MyCastLith_Tuerchen_Video_Store.mp4" if VARIANT == "store" else "MyCastLith_Tuerchen_Video_ohne_Store.mp4"
        out = "/tmp/" + name
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", FR + "%04d.jpg",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
        print("ok", out)
