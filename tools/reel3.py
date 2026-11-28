"""Reel „Unser Musical-Jahr 2026“ – Zahlen zählen hoch (echte Testerdaten, Stand 28.11.2026)."""
import os, subprocess
from PIL import Image
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS

DUR = 17.0
FR = "/home/claude/ig/frames3/"
os.makedirs(FR, exist_ok=True)
BGV = velvet(W, H, seed=201).convert("RGBA")
BGD = stage_dark(W, H, seed=202).convert("RGBA")

INTRO1 = text_layer("Das Musical-Jahr\n2026", serif(110, 800), 600)
INTRO2 = text_layer("unserer 25 Tester:innen", serif_i(64, 500), 860, gold=False, color=CREAM)
STATS = [  # (Zahl, Label, Start, Ende)
    (93, "Theaterabende", 2.4, 4.4),
    (73, "verschiedene Musicals", 4.4, 6.4),
    (49, "Theater", 6.4, 8.2),
    (25, "Städte", 8.2, 10.0),
    (2843, "Darsteller:innen im Tagebuch", 10.0, 12.0),
]
LABELS = {lab: text_layer(lab, serif(70, 800), 900, gold=False, color=CREAM) for _, lab, _, _ in STATS}
REKORD1 = text_layer("Rekord: 1 Fan,", serif(84, 800), 560, gold=False, color=CREAM)
REKORD2 = text_layer("24 Shows.", serif(150, 800), 740)
REKORD3 = text_layer("In einem Jahr.", serif_i(64, 500), 920, gold=False, color=GOLD_LIGHT)
END1 = text_layer("Und wie sah dein Jahr aus?", serif(84, 800), 520)
END2 = text_layer("#MeinMusicalJahr", serif(72, 800), 790, gold=False, color=CREAM)
LOGO = Image.new("RGB", (W, H), (0, 0, 0))
logo(LOGO, 960, 70)
pill(LOGO, "ORIGINAL CAST · LINK IN BIO", 1130, sans(34, 700))
LOGO_L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
LOGO_L.paste(LOGO.convert("RGBA"), (0, 0), LOGO.convert("L").point(lambda v: 255 if v > 8 else 0))

_num_cache = {}


def num_layer(n):
    if n not in _num_cache:
        s = f"{n:,}".replace(",", ".")
        _num_cache[n] = text_layer(s, serif(260, 800), 650)
    return _num_cache[n]


def frame_at(t):
    if t < 2.4:
        img = Image.alpha_composite(BGV, sparkle_layer(t, 3))
        v = fade(t, 0.0, 2.3, .3, .3)
        img = Image.alpha_composite(img, with_alpha(INTRO1, v))
        img = Image.alpha_composite(img, with_alpha(INTRO2, fade(t, .4, 2.3, .3, .3)))
        return img.convert("RGB")
    if t < 12.0:
        img = Image.alpha_composite(BGD, sparkle_layer(t, 5))
        for n, lab, a, b in STATS:
            if a <= t < b:
                k = ease((t - a) / 1.0)
                cur = int(round(n * k))
                v = fade(t, a, b, .2, .25)
                img = Image.alpha_composite(img, with_alpha(num_layer(cur), v))
                img = Image.alpha_composite(img, with_alpha(LABELS[lab], v))
        return img.convert("RGB")
    if t < 14.6:
        img = Image.alpha_composite(BGV, sparkle_layer(t, 8))
        img = Image.alpha_composite(img, with_alpha(REKORD1, fade(t, 12.0, 14.5, .3, .3)))
        img = Image.alpha_composite(img, with_alpha(REKORD2, fade(t, 12.3, 14.5, .3, .3)))
        img = Image.alpha_composite(img, with_alpha(REKORD3, fade(t, 12.7, 14.5, .3, .3)))
        return img.convert("RGB")
    img = Image.alpha_composite(BGV, sparkle_layer(t, 11))
    v = ease((t - 14.6) / .5)
    img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (12, 2, 6, int(120 * v))))
    for lay in (END1, END2, LOGO_L):
        img = Image.alpha_composite(img, with_alpha(lay, v))
    return img.convert("RGB")


if __name__ == "__main__":
    for i in range(int(DUR * FPS)):
        frame_at(i / FPS).save(f"{FR}{i:04d}.jpg", quality=92)
    out = "/home/claude/ig/out2/15_reel_musical-jahr-2026_FERTIG.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", FR + "%04d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    frame_at(1.5).save("/home/claude/ig/out2/15_reel-cover_musical-jahr.jpg", quality=95)
    print("ok", out)
