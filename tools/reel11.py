"""Reel 11: "Du bist Musicalfan, wenn ..." – Programmheft-Look (Schwarz/Weiss/Gelb), Checkliste mit Twist.
Aufruf: python3 reel11.py de|en [zeiten...]"""
import sys, os, math
from PIL import Image, ImageDraw
sys.path.insert(0, ".")
from brand import serif, serif_i, sans, wrap, star

LANG = sys.argv[1] if len(sys.argv) > 1 else "de"
W, H, FPS = 1080, 1920, 30
BLACK = (14, 12, 12)
PAPER = (250, 248, 242)
YEL = (250, 204, 40)
RED = (200, 30, 44)
GREY = (120, 116, 110)

T = {
    "de": dict(
        head1="DU BIST", head2="MUSICALFAN,", head3="WENN …",
        items=["Deine Tickets mehr gekostet haben als deine Klamotten.",
               "Du die Besetzung besser kennst als die Namen deiner Kollegen.",
               "Du bei Minusgraden am Stage Door gewartet hast.",
               "Du dieselbe Show 10× gesehen hast – und nochmal willst.",
               "Du Darsteller:innen allein an der Stimme erkennst.",
               "Du trotzdem nicht mehr weißt, wer 2019 gespielt hat."],
        count="Wie viele treffen auf dich zu?",
        end_k="Für Nr. 6 gibt's jetzt die Lösung:",
        end_s="Dein Musical-Tagebuch. Jeder Abend, jede Besetzung.",
        cta="Kostenlos laden · Link in Bio", small="Schreib deine Zahl in die Kommentare 👇".replace(" 👇", ""),
    ),
    "en": dict(
        head1="YOU'RE A", head2="THEATRE KID,", head3="IF …",
        items=["Your tickets cost more than your wardrobe.",
               "You know the cast better than your coworkers' names.",
               "You've waited at stage door in freezing cold.",
               "You've seen the same show 10 times – and want more.",
               "You recognise performers just by their voice.",
               "You still can't remember who played in 2019."],
        count="How many are you?",
        end_k="For No. 6, there's finally an answer:",
        end_s="Your musical theatre diary. Every night, every cast.",
        cta="Free download · Link in bio", small="Comment your number",
    ),
}[LANG]

HEAD_END = 0.5
STEP = 2.15
ITEM_T = [HEAD_END + i * STEP for i in range(6)]
TWIST_T = ITEM_T[5]
END_T = TWIST_T + 3.2
DUR = END_T + 4.4

LIST_TOP = 560
ROW_H = 178


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def back(x):
    x = min(max(x, 0.0), 1.0)
    c = 1.8
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def checkbox(d, x, y, s, state, p, shake=0.0):
    """state: 'check' (gelb + Haken) oder 'q' (rot + ?)"""
    x += shake
    d.rounded_rectangle([x, y, x + s, y + s], radius=12, outline=BLACK, width=6)
    if p <= 0:
        return
    if state == "check":
        k = back(p)
        inset = min(s * (1 - k) / 2, s / 2 - 8)
        if inset < s / 2 - 8:
          d.rounded_rectangle([x + 6 + inset, y + 6 + inset, x + s - 6 - inset, y + s - 6 - inset], radius=8, fill=YEL)
        if p > 0.4:
            q = ease((p - 0.4) / 0.4)
            a = (x + s * 0.22, y + s * 0.52)
            b = (x + s * 0.43, y + s * 0.72)
            c = (x + s * 0.80, y + s * 0.28)
            if q < 0.4:
                t = q / 0.4
                d.line([a, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)], fill=BLACK, width=11)
            else:
                t = (q - 0.4) / 0.6
                d.line([a, b, (b[0] + (c[0] - b[0]) * t, b[1] + (c[1] - b[1]) * t)], fill=BLACK, width=11,
                       joint="curve")
    else:
        d.rounded_rectangle([x + 6, y + 6, x + s - 6, y + s - 6], radius=8, fill=RED)
        f = serif(int(s * 0.8), 900)
        tw = d.textlength("?", font=f)
        d.text((x + (s - tw) / 2, y + s * 0.02), "?", font=f, fill=PAPER)


def list_frame(t):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    # schwarzer Kopf-Balken wie ein Programmheft
    d.rectangle([0, 0, W, 520], fill=BLACK)
    d.rectangle([0, 520, W, 536], fill=YEL)
    f1, f2 = sans(64, 800), serif(118, 900)
    for txt, f, y, col in [(T["head1"], f1, 150, YEL), (T["head2"], f2, 230, PAPER), (T["head3"], f1, 382, YEL)]:
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, y), txt, font=f, fill=col)
    # Liste
    fi = sans(42, 700)
    fn = serif(54, 900)
    done = 0
    for i, txt in enumerate(T["items"]):
        ti = ITEM_T[i]
        if t < ti:
            break
        p = ease((t - ti) / 0.35)
        y = LIST_TOP + i * ROW_H + (1 - p) * 40
        lay = Image.new("RGBA", (W, ROW_H + 40), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.text((60, 30), f"{i + 1:02d}", font=fn, fill=GREY)
        lines = wrap(txt, fi, 720, ld)
        yy = 26 if len(lines) > 1 else 46
        for l in lines:
            ld.text((170, yy), l, font=fi, fill=BLACK)
            yy += 56
        a = lay.split()[3].point(lambda v: int(v * p))
        lay.putalpha(a)
        im.paste(lay, (0, int(y)), lay)
        d = ImageDraw.Draw(im)
        cp = (t - ti - 0.6) / 0.45
        last = i == 5
        shake = 0
        if last and 0 < t - ti - 0.6 < 0.6:
            shake = math.sin((t - ti) * 60) * 10 * (1 - (t - ti - 0.6) / 0.6)
        checkbox(d, W - 160, y + 52, 92, "q" if last else "check", cp, shake)
        if cp >= 1 and not last:
            done += 1
        d.line([(60, y + ROW_H - 4), (W - 60, y + ROW_H - 4)], fill=(222, 218, 210), width=2)
    # Zaehler unten
    if t > ITEM_T[0] + 0.6:
        f = sans(40, 800)
        txt = f"{done}/6" if t < TWIST_T + 1.0 else "5/6 ?!"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 40, 1660, (W + tw) / 2 + 40, 1740], radius=40, fill=BLACK)
        d.text(((W - tw) / 2, 1676), txt, font=f, fill=YEL)
    return im


def end_frame(lt):
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 22], fill=YEL)
    d.rectangle([0, H - 22, W, H], fill=YEL)

    def ctext(txt, f, cy, col, maxw=900, a=1.0, sp=1.1):
        lines = wrap(txt, f, maxw, d)
        asc, desc = f.getmetrics()
        lh = int((asc + desc) * sp)
        y = cy - lh * len(lines) / 2 + (1 - a) * 40
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for l in lines:
            tw = d.textlength(l, font=f)
            ld.text(((W - tw) / 2, y), l, font=f, fill=col + (int(255 * a),))
            y += lh
        im.paste(lay, (0, 0), lay)

    ctext(T["end_k"], sans(54, 800), 560, YEL, a=ease(lt / 0.35))
    s = back((lt - 0.3) / 0.5)
    if s > 0:
        ctext("MyCastLith", serif(int(150 * max(s, .05)), 900), 800, PAPER)
    ctext(T["end_s"], serif_i(56, 500), 1010, PAPER, maxw=820, a=ease((lt - 0.7) / 0.4))
    p = back((lt - 1.1) / 0.5)
    d = ImageDraw.Draw(im)
    if p > 0:
        fc = sans(48, 800)
        tw = d.textlength(T["cta"], font=fc)
        bw, bh = (tw + 120) * max(p, .01), 120 * max(p, .01)
        d.rounded_rectangle([W / 2 - bw / 2, 1260 - bh / 2, W / 2 + bw / 2, 1260 + bh / 2], radius=bh / 2, fill=YEL)
        if p > 0.85:
            d.text(((W - tw) / 2, 1260 - 30), T["cta"], font=fc, fill=BLACK)
    ctext(T["small"], sans(40, 700), 1440, (200, 196, 186), a=ease((lt - 1.6) / 0.4))
    for k in range(5):
        q = ease((lt - 1.8 - k * 0.08) / 0.3)
        if q > 0:
            star(d, W / 2 + (k - 2) * 90, 1560, 26 * q, YEL, points=5)
    return im


def frame_at(t):
    if t < END_T:
        return list_frame(t)
    lt = t - END_T
    if lt < 0.4:
        # Vorhang-Wisch: schwarz faehrt von oben herunter
        a = list_frame(END_T)
        b = end_frame(lt)
        h = int(H * ease(lt / 0.4))
        a.paste(b.crop((0, H - h, W, H)) if h > 0 else b.crop((0, 0, W, 1)), (0, 0)) if h > 0 else None
        return a
    return end_frame(lt)


if __name__ == "__main__":
    times = sys.argv[2:]
    if times:
        for s in times:
            frame_at(float(s)).save(f"./s11_{LANG}_{s}.jpg", quality=88)
    else:
        out = f"./frames11_{LANG}"
        os.makedirs(out, exist_ok=True)
        for k in range(int(DUR * FPS)):
            frame_at(k / FPS).save(f"{out}/f{k:04d}.jpg", quality=92)
        print("dur", DUR)
