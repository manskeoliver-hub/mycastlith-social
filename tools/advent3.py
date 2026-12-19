"""Post 3. Advent: Adventskranz auf der Buehne, zweisprachige Frage (Engagement)."""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import (velvet, serif, serif_i, sans, text_block, spaced, ornament_line, sparkles,
                   frame, logo, GOLD, GOLD_LIGHT, GOLD_DARK, CREAM)

W, H = 1080, 1350
img = velvet(W, H, seed=7, dark=0.35, spot=True)

# warmes Licht hinter dem Kranz
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([140, 560, 940, 1120], fill=(255, 170, 80, 90))
glow = glow.filter(ImageFilter.GaussianBlur(120))
img = img.convert("RGBA")
img.alpha_composite(glow)

# ---------- Kranz ----------
cx, cy, rx, ry = W // 2, 1000, 330, 105
rng = random.Random(5)
wl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
wf = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dB, dF = ImageDraw.Draw(wl), ImageDraw.Draw(wf)
# Tannenzweige als viele Nadel-Striche entlang der Ellipse
for k in range(2600):
    a = rng.uniform(0, 2 * math.pi)
    rr = rng.uniform(0.78, 1.18)
    x = cx + rx * rr * math.cos(a)
    y = cy + ry * rr * math.sin(a) + rng.uniform(-14, 14)
    ang = a + math.pi / 2 + rng.uniform(-0.9, 0.9)
    L = rng.uniform(16, 34)
    depth = 0.55 + 0.45 * (math.sin(a) * 0.5 + 0.5)  # vorne heller
    g = int(rng.uniform(50, 95) * depth)
    col = (int(g * 0.35), g, int(g * 0.45), 255)
    (dF if math.sin(a) > -0.42 else dB).line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang) * 0.6)], fill=col, width=3)
for k in range(16):
    a = 2 * math.pi * k / 16 + 0.2
    x = cx + rx * 1.02 * math.cos(a)
    y = cy + ry * 1.02 * math.sin(a) + 6
    r = 15 if k % 2 == 0 else 10
    col = GOLD if k % 2 == 0 else (170, 18, 40)
    d = dF if math.sin(a) > 0.15 else dB
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    d.ellipse([x - r * 0.45, y - r * 0.6, x - r * 0.05, y - r * 0.2], fill=(255, 240, 200))

img.alpha_composite(wl.filter(ImageFilter.GaussianBlur(0.4)))
# ---------- Kerzen ----------
cand = [(int(rx*math.cos(math.radians(a))), int(ry*math.sin(math.radians(a)))) for a in (200, 120, 60, 340)]  # (dx, dy) – hinten/vorn
lit = [True, True, True, False]
order = sorted(range(4), key=lambda i: cand[i][1])  # hintere zuerst
flames = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(flames)
halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(halo)
for i in order:
    dx, dy = cand[i]
    x = cx + dx
    base = cy + dy + 14
    h = 250
    top = base - h
    cw = 64
    # Kerzenkoerper mit Schattierung
    body = Image.new("RGBA", (cw, h), (0, 0, 0, 0))
    arr = np.zeros((h, cw, 4), np.uint8)
    xs = np.linspace(-1, 1, cw)
    shade = (0.62 + 0.38 * np.cos(xs * 1.25)) ** 1.2
    c = np.array([248, 236, 214])
    arr[..., :3] = np.clip(shade[None, :, None] * c[None, None, :], 0, 255)
    arr[..., 3] = 255
    body = Image.fromarray(arr, "RGBA")
    m = Image.new("L", (cw, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, cw - 1, h + 20], radius=10, fill=255)
    img.paste(body, (int(x - cw / 2), int(top)), m)
    d = ImageDraw.Draw(img)
    # Docht
    d.line([(x, top), (x, top - 16)], fill=(40, 30, 25), width=4)
    if lit[i]:
        fx, fy = x, top - 16
        hd.ellipse([fx - 120, fy - 170, fx + 120, fy + 60], fill=(255, 190, 90, 120))
        fd.ellipse([fx - 15, fy - 58, fx + 15, fy + 4], fill=(255, 200, 90, 255))
        fd.ellipse([fx - 8, fy - 40, fx + 8, fy - 2], fill=(255, 250, 225, 255))
    else:
        # feiner Rauchfaden: die vierte Kerze wartet
        pass
halo = halo.filter(ImageFilter.GaussianBlur(45))
img.alpha_composite(halo)
img.alpha_composite(flames.filter(ImageFilter.GaussianBlur(2.2)))
img.alpha_composite(wf.filter(ImageFilter.GaussianBlur(0.4)))
img = img.convert("RGB")

# Rahmen + Sterne
sparkles(img, n=22, seed=11, area=(90, 520, W - 90, 640), alpha=0.6)
frame(img, inset=40)

# ---------- Text ----------
spaced(img, "3. ADVENT", sans(30, 700), 120, color=GOLD, tracking=10)
bottom = text_block(img, "Welches Musical gehört für dich zu Weihnachten?", serif(66, 800),
                    top=170, maxw=900, gold=True, spacing=1.1)
ornament_line(img, bottom + 26, width=300)
text_block(img, "Which musical feels like Christmas to you?", serif_i(40, 500),
           top=bottom + 52, maxw=900, color=CREAM, spacing=1.1)

# Pille unten
d = ImageDraw.Draw(img)
cta = "Schreib's in die Kommentare  ·  Comment below"
f = sans(30, 700)
tw = d.textlength(cta, font=f)
yb = 1180
d.rounded_rectangle([(W - tw) / 2 - 40, yb - 32, (W + tw) / 2 + 40, yb + 32], radius=32, fill=(20, 6, 10),
                    outline=GOLD, width=2)
d.text(((W - tw) / 2, yb - 19), cta, font=f, fill=GOLD_LIGHT)
logo(img, 1262, size=34, sub=False)

img.save("./MyCastLith_3_Advent.jpg", quality=93)
