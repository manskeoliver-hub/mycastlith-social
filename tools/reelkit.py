"""Kleine Helfer fuer Reels (1080x1920, 30 fps): Text mit Alpha, Easing, Rendern mit stiller Tonspur."""
import os, subprocess, shutil, math
from PIL import Image, ImageDraw
from brand import wrap

W, H, FPS = 1080, 1920, 30


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def back(x):
    x = min(max(x, 0.0), 1.0)
    c = 1.6
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def fade(t, a, b, fi=.4, fo=.4):
    if t < a or t > b:
        return 0.0
    return min(ease((t - a) / fi) if fi > 0 else 1, ease((b - t) / fo) if fo > 0 else 1)


def ctext(im, txt, f, cy, col, maxw=920, spacing=1.12, alpha=1.0, dy=0, shadow=None, x_center=None):
    """Zentrierter, umbrochener Text um cy. alpha 0..1. Gibt untere Kante zurueck."""
    if alpha <= 0:
        return cy
    xc = W / 2 if x_center is None else x_center
    d = ImageDraw.Draw(im)
    lines = wrap(txt, f, maxw, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * spacing)
    y = cy - lh * len(lines) / 2 + dy
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    a = int(255 * min(alpha, 1))
    for l in lines:
        tw = d.textlength(l, font=f)
        if shadow:
            ld.text((xc - tw / 2 + 3, y + 5), l, font=f, fill=shadow + (int(a * .55),))
        ld.text((xc - tw / 2, y), l, font=f, fill=col + (a,))
        y += lh
    if im.mode == "RGBA":
        im.alpha_composite(lay)
    else:
        im.paste(lay, (0, 0), lay)
    return y


def render(frame_at, dur, out, tmpdir):
    if os.path.isdir(tmpdir):
        shutil.rmtree(tmpdir)
    os.makedirs(tmpdir)
    n = int(round(dur * FPS))
    for k in range(n):
        frame_at(k / FPS).convert("RGB").save(f"{tmpdir}/f{k:04d}.jpg", quality=92)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmpdir}/f%04d.jpg",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmpdir)
    print("ok", out, dur)
