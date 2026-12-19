"""FB-Werbepost: Broadway-Leuchtreklame (Marquee) – neuer Look."""
import sys, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, wrap, star, GOLD, GOLD_LIGHT

W, H = 1080, 1350
rng = random.Random(8)

# ---------- Nacht-Hintergrund mit Bokeh ----------
y = np.linspace(0, 1, H)[:, None]
top = np.array([22, 14, 48]); bot = np.array([60, 10, 30])
bg = (top * (1 - y)[..., None] + bot * y[..., None]).repeat(W, axis=1).astype(np.uint8)
img = Image.fromarray(bg, "RGB").convert("RGBA")
bok = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0))
bd = ImageDraw.Draw(bok)
cols = [(255, 190, 90), (255, 120, 150), (120, 150, 255), (255, 230, 170)]
for _ in range(70):
    x, yy = rng.uniform(0, W / 2), rng.uniform(0, H / 2)
    r = rng.uniform(6, 30)
    c = rng.choice(cols)
    bd.ellipse([x - r, yy - r, x + r, yy + r], fill=c + (int(rng.uniform(30, 90)),))
bok = bok.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
img.alpha_composite(bok)

# ---------- Marquee ----------
X0, Y0, X1, Y1 = 90, 330, W - 90, 930
d = ImageDraw.Draw(img)
# Gehaeuse
d.rounded_rectangle([X0 - 26, Y0 - 26, X1 + 26, Y1 + 26], radius=30, fill=(110, 12, 30))
d.rounded_rectangle([X0 - 26, Y0 - 26, X1 + 26, Y1 + 26], radius=30, outline=(212, 168, 82), width=4)
d.rectangle([X0, Y0, X1, Y1], fill=(24, 8, 14))

# Gluehbirnen (Glow auf Viertelgroesse)
bulbs = []
step = 46
for x in range(X0 - 4, X1 + 6, step):
    bulbs += [(x, Y0 - 13), (x, Y1 + 13)]
for yy in range(Y0 + step - 10, Y1 - 10, step):
    bulbs += [(X0 - 13, yy), (X1 + 13, yy)]
glow = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for (bx, by) in bulbs:
    gd.ellipse([bx / 4 - 7, by / 4 - 7, bx / 4 + 7, by / 4 + 7], fill=(255, 200, 110, 150))
glow = glow.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)
img.alpha_composite(glow)
d = ImageDraw.Draw(img)
for (bx, by) in bulbs:
    d.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(255, 226, 160))
    d.ellipse([bx - 5, by - 6, bx + 2, by + 1], fill=(255, 252, 235))

# Steckbuchstaben-Tafel: weisse Zeilen mit schwarzen Buchstaben
rows = ["JETZT AUCH", "AUF DEM iPHONE", "& ANDROID"]
fr = sans(78, 900)
ry = Y0 + 150
inner = Image.new("RGBA", (W, H), (0, 0, 0, 0))
idr = ImageDraw.Draw(inner)
for i, r in enumerate(rows):
    yy = ry + i * 128
    idr.rectangle([X0 + 40, yy, X1 - 40, yy + 108], fill=(248, 244, 232))
    for k in range(X0 + 40, X1 - 40, 60):
        idr.line([(k, yy + 4), (k, yy + 104)], fill=(228, 222, 206), width=1)
    tw = idr.textlength(r, font=fr)
    idr.text(((W - tw) / 2, yy + 10), r, font=fr, fill=(18, 12, 14))
img.alpha_composite(inner)
d = ImageDraw.Draw(img)

# Leuchtschrift oben im Marquee
ft = serif_i(84, 700)
name = "MyCastLith"
tw = d.textlength(name, font=ft)
neon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
nd = ImageDraw.Draw(neon)
nd.text(((W - tw) / 2, Y0 + 22), name, font=ft, fill=(255, 120, 160, 255))
ng = neon.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(3)).resize((W, H))
img.alpha_composite(ng)
img.alpha_composite(ng)
d = ImageDraw.Draw(img)
d.text(((W - tw) / 2, Y0 + 22), name, font=ft, fill=(255, 232, 240))

# Sockel-Zeile im Marquee
fs = sans(30, 800)
s = "DAS MUSICAL-TAGEBUCH  ·  TÄGLICH GEÖFFNET"
tw = d.textlength(s, font=fs)
d.text(((W - tw) / 2, Y1 - 62), s, font=fs, fill=GOLD_LIGHT)


# ---------- Text oben/unten ----------
def ctext(txt, f, yy, col, maxw=920, sp=1.12):
    lines = wrap(txt, f, maxw, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * sp)
    for l in lines:
        t = d.textlength(l, font=f)
        d.text(((W - t) / 2, yy), l, font=f, fill=col)
        yy += lh
    return yy


ctext("Heute Abend auf dem Spielplan:", serif_i(52, 500), 120, (255, 236, 220))
ctext("DEIN NÄCHSTER THEATERABEND", sans(34, 800), 205, GOLD_LIGHT)

yy = ctext("Jeder Abend. Jede Besetzung.", serif(56, 800), 990, (255, 244, 230), maxw=1000)
yy = ctext("Für immer.", serif_i(56, 600), yy - 6, (255, 150, 180))
ctext("Über 2.200 Theaterabende schon eingetragen", serif_i(38, 500), yy + 8, (230, 200, 190))

# CTA-Pille
cta = "Kostenlos laden  ·  App Store & Google Play"
fc = sans(34, 800)
tw = d.textlength(cta, font=fc)
cy = 1280
d.rounded_rectangle([(W - tw) / 2 - 46, cy - 44, (W + tw) / 2 + 46, cy + 44], radius=44, fill=(255, 205, 90))
d.text(((W - tw) / 2, cy - 22), cta, font=fc, fill=(40, 10, 16))

img.convert("RGB").save("./MyCastLith_FB_Marquee.jpg", quality=93)
