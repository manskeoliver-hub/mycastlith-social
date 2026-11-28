"""Reel „Original Cast“ – 15 Sek., 1080x1920, 30 fps, ohne Filmen."""
import os, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
from brand import *

W, H, FPS, DUR = 1080, 1920, 30, 15.0
FR = "/home/claude/ig/frames/"
os.makedirs(FR, exist_ok=True)

BG = velvet(W, H, seed=77).convert("RGBA")
BADGE = badge()  # 760x470
CURTAIN = velvet(W // 2 + 40, H, seed=78, spot=False).convert("RGBA")


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def fade(t, a, b, fi=.4, fo=.4):
    """Sichtbarkeit 0..1 zwischen a und b mit Ein-/Ausblendung."""
    if t < a or t > b:
        return 0
    return min(ease((t - a) / fi), ease((b - t) / fo))


def text_layer(text, f, cy, maxw=900, gold=True, color=CREAM):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    base = Image.new("RGB", (W, H), (0, 0, 0))
    m = Image.new("L", (W, H), 0)
    tmp = Image.new("RGB", (W, H))
    # Maske über text_block erzeugen
    text_block(tmp, text, f, cy=cy, maxw=maxw, color=(255, 255, 255), shadow=False)
    m = tmp.convert("L")
    sh = m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .6))
    lay.paste((0, 0, 0, 255), (0, 6), sh)
    fill = gold_fill(W, H).convert("RGBA") if gold else Image.new("RGBA", (W, H), color + (255,))
    lay.paste(fill, (0, 0), m)
    return lay


def with_alpha(layer, a):
    if a >= 1:
        return layer
    r, g, b, al = layer.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))


# Textebenen vorbereiten (Instagram-sichere Zone: oberes/mittleres Drittel)
T1 = text_layer("Diesen Ausweis gibt es nur einmal.", serif(92, 800), 470)
T2 = text_layer("Für die ersten Fans von MyCastLith.", serif(78, 800), 470, color=CREAM, gold=False)
T3 = text_layer("Wer vor dem Start dabei ist, behält ihn für immer.", serif(74, 800), 470)
T4 = text_layer("Danach ist der Vorhang zu.", serif(100, 800), 760)
END = Image.new("RGBA", (W, H), (0, 0, 0, 0))
tmp = Image.new("RGB", (W, H), (0, 0, 0))
logo_img = Image.new("RGB", (W, H), (0, 0, 0))
logo(logo_img, 700, 84)
END.paste(logo_img.convert("RGBA"), (0, 0), logo_img.convert("L").point(lambda v: 255 if v > 8 else 0))
pill_img = Image.new("RGB", (W, H), (0, 0, 0))
pill(pill_img, "PLATZ SICHERN · LINK IN BIO", 1050, sans(36, 700))
END.paste(pill_img.convert("RGBA"), (0, 0), pill_img.convert("L").point(lambda v: 255 if v > 8 else 0))
END_T = text_layer("Werde Original Cast.", serif(64, 700), 890, color=CREAM, gold=False)


def sparkle_layer(t, seed):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    import random
    rng = random.Random(seed)
    for i in range(30):
        x, y = rng.uniform(80, 1000), rng.uniform(700, 1400)
        ph = rng.uniform(0, 6.28)
        sp = rng.uniform(1.5, 3.5)
        a = (math.sin(t * sp + ph) + 1) / 2
        r = rng.choice([5, 7, 10, 13]) * (0.6 + 0.6 * a)
        star(d, x, y, r, GOLD_LIGHT + (int(220 * a),))
    g = lay.filter(ImageFilter.GaussianBlur(5))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out = Image.alpha_composite(out, g)
    return Image.alpha_composite(out, lay)


def frame_at(t):
    img = BG.copy()
    # leichter Kamera-Zoom auf den Hintergrund
    # Ausweis: fliegt rein (0–1.2s), schwebt danach
    bw0, bh0 = BADGE.size
    if t < 10.2:
        k = ease(t / 1.2)
        scale = 0.55 + 0.45 * k + 0.02 * math.sin(t * 1.6)
        yoff = (1 - k) * 260 + 10 * math.sin(t * 1.3)
        alpha = k
        bw, bh = int(bw0 * scale), int(bh0 * scale)
        b = BADGE.resize((bw, bh), Image.LANCZOS)
        # Glanzstreifen läuft über den Ausweis
        sx = ((t * 0.55) % 1.6 - 0.3) * bw
        shine = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(shine).polygon([(sx, 0), (sx + 70, 0), (sx - 60, bh), (sx - 130, bh)], fill=70)
        shine = shine.filter(ImageFilter.GaussianBlur(8))
        b.paste((255, 245, 210, 255), (0, 0), Image.composite(shine, Image.new("L", (bw, bh), 0), b.split()[-1]))
        b = with_alpha(b, alpha)
        img = Image.alpha_composite(img, sparkle_layer(t, 9) if t > 1 else img.copy())
        pos = ((W - bw) // 2, int(780 + (bh0 - bh) / 2 + yoff))
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sm).rounded_rectangle([pos[0], pos[1] + 30, pos[0] + bw, pos[1] + bh + 30], radius=40,
                                             fill=int(160 * alpha))
        shadow.putalpha(sm.filter(ImageFilter.GaussianBlur(30)))
        img = Image.alpha_composite(img, shadow)
        img.alpha_composite(b, pos)
    # Texte
    for lay, a, b in [(T1, 0.3, 3.0), (T2, 3.2, 6.2), (T3, 6.4, 10.0)]:
        v = fade(t, a, b)
        if v > 0:
            img = Image.alpha_composite(img, with_alpha(lay, v))
    # Vorhang schließt 9.8–11.3
    if t >= 9.8:
        k = ease((t - 9.8) / 1.5)
        cw = CURTAIN.size[0]
        left_x = int(-cw + k * cw)
        right_x = int(W - k * cw)
        img.alpha_composite(CURTAIN, (left_x, 0))
        img.alpha_composite(CURTAIN.transpose(Image.FLIP_LEFT_RIGHT), (right_x, 0))
        v = fade(t, 11.0, 13.0, .4, .4)
        if v > 0:
            img = Image.alpha_composite(img, with_alpha(T4, v))
    if t >= 12.8:
        v = ease((t - 12.8) / .6)
        dark = Image.new("RGBA", (W, H), (12, 2, 6, int(150 * v)))
        img = Image.alpha_composite(img, dark)
        img = Image.alpha_composite(img, with_alpha(END, v))
        img = Image.alpha_composite(img, with_alpha(END_T, v))
    return img.convert("RGB")


if __name__ == "__main__":
    n = int(DUR * FPS)
    for i in range(n):
        frame_at(i / FPS).save(f"{FR}{i:04d}.jpg", quality=92)
    out = "/home/claude/ig/out/01_reel_original-cast_FERTIG.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", FR + "%04d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    print("ok", out)
