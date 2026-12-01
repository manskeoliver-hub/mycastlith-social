"""Erklär-Reel für das Adventskalender-Türchen von @musicalchallenge – ca. 21 Sek."""
import os, subprocess, math
from PIL import Image, ImageDraw
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS

DUR = 21.0
FR = "/tmp/frames4/"
os.makedirs(FR, exist_ok=True)
BGV = velvet(W, H, seed=301).convert("RGBA")
BGD = stage_dark(W, H, seed=302).convert("RGBA")
TK = ticket(title="DEINE LIEBLINGSSHOW", sub="Reihe ?  ·  Platz ?  ·  Cast ?")
BADGE = badge()


def L(text, f, cy, gold=True, color=CREAM, maxw=900):
    return text_layer(text, f, cy, maxw=maxw, gold=gold, color=color)


def logo_layer(cy, size):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    logo(im, cy, size)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.paste(im.convert("RGBA"), (0, 0), im.convert("L").point(lambda v: 255 if v > 8 else 0))
    return lay


S1a = L("Kennst du das?", serif(110, 800), 520)
S1b = L("Tolle Show gesehen …\naber wer hat eigentlich gespielt?", serif_i(60, 500), 760, gold=False)
S2a = L("Das Ticket im Schuhkarton.\nDie Fotos irgendwo im Handy.", serif(68, 800), 470, gold=False)
S3a = L("Dafür gibt es jetzt", serif_i(60, 500), 560, gold=False, color=GOLD_LIGHT)
S3logo = logo_layer(760, 110)
FEAT = [
    ("1", "Show eintragen", "Musical, Theater, Datum, Platz"),
    ("2", "Cast festhalten", "auch Cover, Swings & Zweitbesetzung"),
    ("3", "Polaroid & Gefühl", "dein Foto, dein Lieblingsmoment"),
    ("4", "Sammeln & teilen", "Stempel, Abzeichen & Jahresrückblick"),
]
FEAT_L = [(L(n, serif(300, 800), 560), L(t, serif(84, 800), 860, gold=False),
           L(s, sans(42, 500), 990, gold=False, color=(235, 220, 200))) for n, t, s in FEAT]
S5a = L("Heute hinter dem Türchen:", serif_i(60, 500), 420, gold=False, color=GOLD_LIGHT)
S5b = L("1 Jahr Logenplatz", serif(104, 800), 560)
S6a = L("Wie du gewinnst?", serif(96, 800), 560)
S6b = L("Steht in der Beschreibung", serif_i(58, 500), 720, gold=False)
S6logo = logo_layer(960, 80)
S6c = L("@mycastlith", sans(48, 700), 1120, gold=False, color=GOLD_LIGHT)


def comp(img, lay, v):
    return Image.alpha_composite(img, with_alpha(lay, v)) if v > 0 else img


def frame_at(t):
    if t < 3.0:  # Kennst du das?
        img = BGD.copy()
        img = comp(img, S1a, fade(t, 0.1, 2.9, .3, .3))
        img = comp(img, S1b, fade(t, 0.7, 2.9, .3, .3))
    elif t < 6.0:  # Problem
        img = BGD.copy()
        k = ease((t - 3.0) / 0.8)
        tk = TK.rotate(-4 + 3 * math.sin(t), resample=Image.BICUBIC, expand=True)
        y = int(1900 - k * 1080)
        img.alpha_composite(with_alpha(tk, fade(t, 3.0, 5.9, .2, .3)), ((W - tk.size[0]) // 2, y))
        img = comp(img, S2a, fade(t, 3.2, 5.9, .3, .3))
    elif t < 8.5:  # Logo
        img = Image.alpha_composite(BGV, sparkle_layer(t, 3))
        img = comp(img, S3a, fade(t, 6.0, 8.4, .3, .3))
        img = comp(img, S3logo, fade(t, 6.4, 8.4, .4, .3))
    elif t < 14.5:  # 4 Funktionen à 1,5 s
        img = BGD.copy()
        i = min(3, int((t - 8.5) / 1.5))
        a = 8.5 + i * 1.5
        v = fade(t, a, a + 1.5, .2, .2)
        for lay in FEAT_L[i]:
            img = comp(img, lay, v)
        spaced(img, f"{i+1}/4", sans(30, 700), 1250, GOLD_DARK, 4) if False else None
    elif t < 18.0:  # Gewinn
        img = Image.alpha_composite(BGV, sparkle_layer(t, 6))
        v = fade(t, 14.5, 17.9, .3, .3)
        img = comp(img, S5a, v)
        img = comp(img, S5b, fade(t, 14.8, 17.9, .3, .3))
        k = ease((t - 15.0) / .8)
        if k > 0:
            sc = 0.7 + 0.3 * k
            b = BADGE.resize((int(BADGE.size[0] * sc), int(BADGE.size[1] * sc)), Image.LANCZOS)
            img.alpha_composite(with_alpha(b, min(k, fade(t, 15.0, 17.9, .3, .3))),
                                ((W - b.size[0]) // 2, 760 + (BADGE.size[1] - b.size[1]) // 2))
    else:  # Teilnahme
        img = Image.alpha_composite(BGV, sparkle_layer(t, 9))
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (12, 2, 6, 110)))
        v = ease((t - 18.0) / .4)
        for lay in (S6a, S6b, S6logo, S6c):
            img = comp(img, lay, v)
    return img.convert("RGB")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1:]]
        ims = [frame_at(t).resize((270, 480)) for t in ts]
        S = Image.new("RGB", (len(ims) * 280 + 10, 500), "white")
        for i, im in enumerate(ims):
            S.paste(im, (10 + i * 280, 10))
        S.save("/tmp/s_reel4.jpg")
    else:
        for i in range(int(DUR * FPS)):
            frame_at(i / FPS).save(f"{FR}{i:04d}.jpg", quality=92)
        out = "/tmp/MyCastLith_Adventskalender_Tuerchen.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", FR + "%04d.jpg",
                        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
        print("ok", out)
