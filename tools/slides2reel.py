"""Macht aus 1080x1350-Bildern (Einzelbild oder Karussell) ein 1080x1920-Reel.

Aufruf: python3 slides2reel.py AUSGABE.mp4 SEK_PRO_FOLIE bild1.jpg [bild2.jpg ...]
- Hintergrund: unscharfe, abgedunkelte Version der aktuellen Folie (füllt 9:16)
- Folie mittig, langsamer Zoom (Ken Burns), weiche Überblendung zwischen Folien
- Einzelbild: 7 Sekunden mit Zoom + Funkeln
- stumme Tonspur (Musik in Instagram hinzufügen)
"""
import os, sys, subprocess, tempfile, math
from PIL import Image, ImageFilter, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import sparkles  # noqa: E402

W, H, FPS, XF = 1080, 1920, 30, 0.45


def bg_for(img):
    b = img.resize((W, int(W * img.size[1] / img.size[0])))
    b = b.resize((int(b.size[0] * H / b.size[1] * 1.0), H)) if b.size[1] < H else b
    b = b.crop(((b.size[0] - W) // 2, (b.size[1] - H) // 2, (b.size[0] - W) // 2 + W, (b.size[1] - H) // 2 + H))
    b = b.filter(ImageFilter.GaussianBlur(40))
    return ImageEnhance.Brightness(b).enhance(0.45)


def render(out, per, paths):
    slides = [Image.open(p).convert("RGB").resize((1080, 1350), Image.LANCZOS) for p in paths]
    bgs = [bg_for(s) for s in slides]
    single = len(slides) == 1
    dur = 7.0 if single else per * len(slides)
    tmp = tempfile.mkdtemp()
    n = int(dur * FPS)
    for i in range(n):
        t = i / FPS
        k = min(len(slides) - 1, int(t / per)) if not single else 0
        local = (t - k * per) / (dur if single else per)
        def frame_of(j, loc):
            z = 1.0 + 0.05 * loc
            s = slides[j].resize((int(1080 * z * 0.96), int(1350 * z * 0.96)), Image.LANCZOS)
            f = bgs[j].copy()
            f.paste(s, ((W - s.size[0]) // 2, (H - s.size[1]) // 2 - 40))
            return f
        f = frame_of(k, local)
        if not single and k + 1 < len(slides):
            into = (t - k * per) - (per - XF)
            if into > 0:
                f = Image.blend(f, frame_of(k + 1, 0.0), min(1.0, into / XF))
        if single:
            sp = f.copy()
            sparkles(sp, 14, seed=int(t * 3), area=(60, 60, 1020, 260), alpha=0.6 + 0.4 * math.sin(t * 2) ** 2)
            sparkles(sp, 10, seed=int(t * 3) + 99, area=(60, 1660, 1020, 1860), alpha=0.6)
            f = sp
        f.save(f"{tmp}/{i:04d}.jpg", quality=90)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%04d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
    print("ok", out, f"{dur:.1f}s")


if __name__ == "__main__":
    render(sys.argv[1], float(sys.argv[2]), sys.argv[3:])
