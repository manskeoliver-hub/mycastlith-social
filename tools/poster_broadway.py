"""Englisches Poster fuer US/UK-Facebook-Gruppen (Broadway Theater)."""
import sys
from PIL import Image, ImageDraw
sys.path.insert(0, ".")
from brand import (velvet, serif, serif_i, sans, text_block, spaced, star, frame, pill, paste_shadowed,
                   GOLD, GOLD_LIGHT, GOLD_DARK, CREAM, INK)

W, H = 1080, 1350
img = velvet(W, H, seed=3, dark=0.15)
frame(img, inset=40)
spaced(img, "FOR EVERY THEATRE FAN", sans(30, 700), 118, color=GOLD, tracking=9)
text_block(img, "Who was actually on stage that night?", serif(70, 800), top=160, maxw=900, gold=True, spacing=1.08)

# ---------- Phone-Mockup (eigene englische Ansicht) ----------
pw, ph = 380, 700
phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
d = ImageDraw.Draw(phone)
d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=46, fill=(18, 8, 12), outline=GOLD, width=4)
# Kopfkarte
d.rounded_rectangle([22, 40, pw - 22, 230], radius=22, fill=(120, 14, 32), outline=(200, 150, 80), width=2)
d.text((44, 62), "MY 2026", font=sans(20, 700), fill=GOLD_LIGHT)
d.text((44, 88), "38 NIGHTS", font=serif(46, 800), fill=(255, 246, 230))
d.text((44, 146), "at the theatre this year", font=serif_i(22, 500), fill=CREAM)
d.rounded_rectangle([44, 184, 250, 218], radius=17, fill=GOLD)
d.text((62, 190), "Share my year", font=sans(18, 700), fill=INK)
# Meine Shows
d.text((pw / 2 - d.textlength("My Shows", font=serif_i(26, 500)) / 2, 248), "My Shows", font=serif_i(26, 500),
       fill=GOLD_LIGHT)
d.rounded_rectangle([22, 292, pw - 22, 600], radius=20, fill=(251, 244, 230))
rows = [("Wicked", 13), ("Les Misérables", 11), ("Hamilton", 8), ("Phantom of the Opera", 7), ("Hadestown", 6)]
y = 310
for i, (n, c) in enumerate(rows):
    d.text((40, y), str(i + 1), font=sans(22, 800), fill=(150, 20, 40))
    nm = n if d.textlength(n, font=sans(19, 700)) < 230 else n[:20] + "…"
    d.text((68, y + 2), nm, font=sans(19, 700), fill=INK)
    d.text((pw - 74, y), f"{c}×", font=serif(22, 800), fill=(150, 20, 40))
    d.rounded_rectangle([68, y + 32, 68 + int(230 * c / 13), y + 38], radius=3, fill=GOLD)
    y += 52
d.text((pw / 2 - d.textlength("See all 143 nights", font=sans(17, 700)) / 2, 578), "See all 143 nights",
       font=sans(17, 700), fill=(150, 20, 40))
# Tab-Leiste
d.rounded_rectangle([22, 620, pw - 22, 676], radius=26, fill=(40, 16, 22), outline=(120, 90, 50), width=1)
for k, t in enumerate(["Diary", "What's on", "Foyer", "Planned", "Profile"]):
    cx = 22 + (pw - 44) * (k + .5) / 5
    f = sans(14, 700)
    if k == 4:
        d.rounded_rectangle([cx - 34, 628, cx + 34, 668], radius=18, fill=GOLD)
    d.text((cx - d.textlength(t, font=f) / 2, 640), t, font=f, fill=INK if k == 4 else CREAM)
paste_shadowed(img, phone, (90, 400))

# ---------- Features ----------
dd = ImageDraw.Draw(img)
feats = [("Every night", "Show, seat, photos, stars"),
         ("Snap the cast board", "Roles filled in automatically"),
         ("Your performers", "Every Elphaba you've seen"),
         ("Your year", "A recap card to share")]
y = 445
for t, s in feats:
    star(dd, 535, y + 28, 15, GOLD_LIGHT)
    dd.text((565, y), t, font=serif(40, 700), fill=GOLD_LIGHT)
    lines = []
    text_block(img, s, sans(29, 500), top=y + 56, maxw=420, color=CREAM, align="left", x0=565, shadow=False,
               spacing=1.15)
    y += 150

# ---------- Fuss ----------
spaced(img, "MyCastLith", serif(60, 700), 1128, color=GOLD_LIGHT, tracking=2)
spaced(img, "YOUR MUSICAL THEATRE DIARY", sans(24, 600), 1180, color=GOLD, tracking=6)
pill(img, "FREE ON GOOGLE PLAY  ·  iPHONE SOON", 1258, f=sans(32, 800))
img.save("./poster_broadway_mycastlith.jpg", quality=93)
