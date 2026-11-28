"""Reel „POV: Dein erstes Ticket“ – 15 Sek., ohne Filmen."""
import os, math, subprocess
from PIL import Image, ImageDraw, ImageFilter
from brand import *
from reel import text_layer, with_alpha, fade, ease, sparkle_layer, W, H, FPS, DUR

FR = "/home/claude/ig/frames2/"
os.makedirs(FR, exist_ok=True)
BG = stage_dark(W, H, seed=90).convert("RGBA")
BGV = velvet(W, H, seed=91).convert("RGBA")
TK = ticket().resize((int(ticket().size[0] * 1.35), int(ticket().size[1] * 1.35)), Image.LANCZOS)

T = [
    (text_layer("POV: Du findest dein allererstes Musical-Ticket.", serif(84, 800), 470), 0.2, 3.4),
    (text_layer("Du weißt noch genau, wie du geweint hast.", serif(80, 800), 470, gold=False), 3.6, 6.6),
    (text_layer("Aber nicht mehr, wer an dem Abend gespielt hat.", serif(80, 800), 470), 6.8, 9.8),
]
T4 = text_layer("Nie wieder vergessen.", serif(104, 800), 560)
T5 = text_layer("Was war deine erste Show?", serif(80, 800), 1210, gold=False)
T6 = text_layer("Schreib sie in die Kommentare.", serif_i(52, 500), 1400, gold=False, color=GOLD_LIGHT)
LOGO = Image.new("RGB", (W, H), (0, 0, 0))
logo(LOGO, 880, 76)
LOGO_L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
LOGO_L.paste(LOGO.convert("RGBA"), (0, 0), LOGO.convert("L").point(lambda v: 255 if v > 8 else 0))


def frame_at(t):
    if t < 10.0:
        img = BG.copy()
        k = ease(t / 1.6)
        ang = (1 - k) * 25 + 3 * math.sin(t * 1.1)
        tk = TK.rotate(ang, resample=Image.BICUBIC, expand=True)
        y = int(1950 - k * 1070 + 12 * math.sin(t * 1.4))
        img = Image.alpha_composite(img, sparkle_layer(t, 4)) if t > 1.5 else img
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        m = Image.new("L", (W, H), 0)
        m.paste(tk.split()[-1].point(lambda v: int(v * .6)), ((W - tk.size[0]) // 2 + 10, y + 40))
        sh.putalpha(m.filter(ImageFilter.GaussianBlur(28)))
        img = Image.alpha_composite(img, sh)
        img.alpha_composite(tk, ((W - tk.size[0]) // 2, y))
        for lay, a, b in T:
            v = fade(t, a, b)
            if v > 0:
                img = Image.alpha_composite(img, with_alpha(lay, v))
        if t > 9.4:  # Überblendung zum Samt
            img = Image.blend(img, BGV, ease((t - 9.4) / .6))
        return img.convert("RGB")
    img = BGV.copy()
    img = Image.alpha_composite(img, sparkle_layer(t, 7))
    v = fade(t, 10.0, 12.6, .4, .4)
    if v > 0:
        img = Image.alpha_composite(img, with_alpha(T4, v))
        img = Image.alpha_composite(img, with_alpha(LOGO_L, v))
    if t >= 12.4:
        v = ease((t - 12.4) / .5)
        img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (12, 2, 6, int(150 * v))))
        img = Image.alpha_composite(img, with_alpha(LOGO_L, v))
        img = Image.alpha_composite(img, with_alpha(T5, v))
        img = Image.alpha_composite(img, with_alpha(T6, v))
    return img.convert("RGB")


if __name__ == "__main__":
    for i in range(int(DUR * FPS)):
        frame_at(i / FPS).save(f"{FR}{i:04d}.jpg", quality=92)
    out = "/home/claude/ig/out/03_reel_erstes-ticket_FERTIG.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", FR + "%04d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    print("ok", out)
