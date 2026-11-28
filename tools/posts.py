import os
from PIL import Image, ImageDraw
from brand import *

OUT = "/home/claude/ig/out/"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
SW, SH = 1080, 1920


def save(img, name):
    img.convert("RGB").save(OUT + name, quality=95)
    print("ok", name)


# ---------- 7: Original Cast (statisch) ----------
def post_original_cast():
    img = velvet(W, H, seed=4)
    frame(img)
    spaced(img, "NUR VOR DEM START", sans(28, 700), 150, GOLD, 9)
    text_block(img, "Diesen Ausweis gibt es nur einmal.", serif(70, 800), top=195, maxw=860, gold=True)
    sparkles(img, 18, seed=5, area=(80, 420, 1000, 1000))
    b = badge()
    paste_shadowed(img, b, ((W - b.size[0]) // 2, 470))
    text_block(img, "Für die ersten Fans von MyCastLith.\nDanach ist der Vorhang zu.", serif_i(40, 500),
               top=1010, maxw=880, color=CREAM)
    pill(img, "PLATZ SICHERN · LINK IN BIO", 1200, sans(30, 700))
    save(img, "07_original-cast.jpg")


# ---------- 8: Erste Show (Frage) ----------
def post_erste_show():
    img = stage_dark(W, H)
    frame(img)
    spaced(img, "KOMMENTAR-RUNDE", sans(28, 700), 150, GOLD, 9)
    text_block(img, "Was war deine allererste Show?", serif(84, 800), top=200, maxw=880, gold=True)
    sparkles(img, 14, seed=8, area=(100, 520, 980, 960))
    t = ticket()
    paste_shadowed(img, t, ((W - t.size[0]) // 2, 560))
    text_block(img, "Musical, Jahr, und was du gefühlt hast.\nWir lesen jede Antwort.", serif_i(38, 500),
               top=1000, maxw=880)
    logo(img, 1200, 40)
    save(img, "08_erste-show-frage.jpg")


# ---------- Karussell: So funktioniert's ----------
def carousel_howto():
    slides = [
        ("IN 4 SCHRITTEN", "So rettest du jeden Theaterabend.", "Wisch nach links  →", None),
        ("SCHRITT 1", "Show eintragen", "Musical, Theater, Datum – und dein Platz. In Sekunden.", "1"),
        ("SCHRITT 2", "Cast festhalten", "Wer hat heute gespielt? Erstbesetzung, Cover, Swing – nie wieder vergessen.", "2"),
        ("SCHRITT 3", "Polaroid & Gefühl", "Dein Foto, deine Notiz, dein Lieblingsmoment. Genau so, wie es war.", "3"),
        ("SCHRITT 4", "Sammeln & teilen", "Backstage-Pass, „Gesehen“-Stempel, Abzeichen – und am Ende dein Jahresrückblick.", "4"),
        ("NUR VOR DEM START", "Werde Original Cast.", "Der goldene Ausweis für die ersten Fans. Für immer.", "cta"),
    ]
    for i, (kicker, title, body, num) in enumerate(slides, 1):
        img = velvet(W, H, seed=10 + i) if num in (None, "cta") else stage_dark(W, H, seed=i)
        frame(img)
        spaced(img, kicker, sans(28, 700), 160, GOLD, 9)
        if num is None:
            text_block(img, title, serif(96, 800), cy=600, maxw=860, gold=True)
            ornament_line(img, 860)
            text_block(img, body, sans(36, 600), cy=960, color=CREAM)
            sparkles(img, 20, seed=i, area=(90, 260, 990, 460))
            sparkles(img, 8, seed=i + 50, area=(90, 1100, 990, 1220))
        elif num == "cta":
            text_block(img, title, serif(88, 800), top=230, maxw=860, gold=True)
            b = badge().resize((680, 420), Image.LANCZOS)
            paste_shadowed(img, b, ((W - b.size[0]) // 2, 520))
            text_block(img, body, serif_i(40, 500), top=1000, maxw=940)
            pill(img, "LINK IN BIO", 1180, sans(32, 700))
        else:
            # große Ziffer
            text_block(img, num, serif(360, 800), cy=520, gold=True, shadow=True)
            text_block(img, title, serif(84, 800), cy=830, maxw=880, color=CREAM)
            ornament_line(img, 935)
            text_block(img, body, sans(38, 500), top=990, maxw=820, color=(235, 220, 200), spacing=1.3)
        spaced(img, f"{i}/{len(slides)}", sans(24, 600), 1262, GOLD_DARK, 4)
        save(img, f"04_karussell-so-gehts_{i}.jpg")


# ---------- Karussell: Red Flags ----------
def carousel_redflags():
    flags = [
        "Hat dieselbe Show viermal gesehen. Diesen Monat.",
        "Kennt die Zweitbesetzung besser als die eigenen Nachbarn.",
        "Plant Städtereisen nur nach Spielplänen.",
        "Besitzt einen eigenen Ordner nur für Programmhefte.",
        "Weint schon bei der Ouvertüre.",
        "Steht bei 2 Grad eine Stunde am Stage Door.",
        "Kann jede Cast-Änderung der letzten drei Jahre aufsagen.",
    ]
    n = len(flags) + 2
    # Titel
    img = velvet(W, H, seed=21)
    frame(img)
    d = ImageDraw.Draw(img)
    flag(d, W / 2 - 40, 250, 120)
    text_block(img, "7 Red Flags bei Musicalfans", serif(100, 800), cy=640, maxw=860, gold=True)
    text_block(img, "(Nr. 5 trifft uns alle.)", serif_i(44, 500), cy=900)
    text_block(img, "Wisch nach links  →", sans(34, 600), cy=1080, color=CREAM)
    spaced(img, f"1/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
    save(img, "02_karussell-red-flags_1.jpg")
    for i, t in enumerate(flags, 2):
        img = stage_dark(W, H, seed=i)
        frame(img)
        d = ImageDraw.Draw(img)
        flag(d, W / 2 - 34, 240, 100)
        spaced(img, f"RED FLAG NR. {i-1}", sans(30, 700), 420, GOLD, 9)
        fs = 78 if len(t) < 45 else 66
        text_block(img, t, serif(fs, 800), cy=720, maxw=860, color=CREAM)
        ornament_line(img, 1000)
        text_block(img, "Erwischt? Markier jemanden.", serif_i(36, 500), cy=1080, color=GOLD_LIGHT)
        spaced(img, f"{i}/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
        save(img, f"02_karussell-red-flags_{i}.jpg")
    img = velvet(W, H, seed=29)
    frame(img)
    text_block(img, "Alle 7?", serif(130, 800), cy=380, gold=True)
    text_block(img, "Dann bist du hier genau richtig.", serif(64, 700), cy=590, maxw=860, color=CREAM)
    ornament_line(img, 720)
    text_block(img, "MyCastLith hält jede Show fest – mit Cast, Platz und Gänsehaut.", sans(36, 500),
               cy=840, maxw=820, color=(235, 220, 200), spacing=1.3)
    pill(img, "FOLGEN FÜR MEHR", 1030, sans(32, 700))
    logo(img, 1170, 38)
    spaced(img, f"{n}/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
    save(img, f"02_karussell-red-flags_{n}.jpg")


# ---------- Reel-Titelbilder (9:16, wichtiges in der 4:5-Mitte) ----------
def covers():
    specs = [
        ("01_reel-cover_original-cast.jpg", "NUR VOR DEM START", "Diesen Ausweis gibt es nur einmal.", True, "badge"),
        ("03_reel-cover_erstes-ticket.jpg", "POV", "Du findest dein allererstes Musical-Ticket.", False, "ticket"),
        ("05_reel-cover_gruender.jpg", "TEIL 1/5", "Ich baue ganz allein eine App für Musicalfans.", False, None),
    ]
    for name, kicker, title, vel, art in specs:
        img = velvet(SW, SH, seed=len(name)) if vel else stage_dark(SW, SH, seed=len(name))
        top = (SH - 1350) // 2  # 285
        spaced(img, kicker, sans(32, 700), top + 150, GOLD, 10)
        y = text_block(img, title, serif(88, 800), top=top + 210, maxw=880, gold=True)
        if art == "badge":
            sparkles(img, 16, seed=3, area=(100, top + 600, 980, top + 1120))
            b = badge().resize((700, 433), Image.LANCZOS)
            paste_shadowed(img, b, ((SW - b.size[0]) // 2, top + 640))
        elif art == "ticket":
            t = ticket()
            paste_shadowed(img, t, ((SW - t.size[0]) // 2, top + 640))
        else:
            ornament_line(img, top + 700)
            text_block(img, "Folg mir bis zum Store-Start.", serif_i(48, 500), cy=top + 800)
            logo(img, top + 960, 52)
        save(img, name)


# ---------- Stories ----------
def stories():
    # 1 Original Cast mit Platz für Link-Sticker
    img = velvet(SW, SH, seed=41)
    logo(img, 210, 42)
    spaced(img, "NUR VOR DEM STORE-START", sans(30, 700), 400, GOLD, 9)
    text_block(img, "Werde Original Cast", serif(112, 800), cy=610, maxw=900, gold=True)
    sparkles(img, 22, seed=4, area=(60, 760, 1020, 1320))
    b = badge(760, 470)
    paste_shadowed(img, b, ((SW - b.size[0]) // 2, 800))
    text_block(img, "Nur einmal. Nur für die Ersten.", serif_i(46, 500), cy=1380)
    text_block(img, "Platz sichern  ↓", sans(40, 700), cy=1500, color=GOLD_LIGHT)
    # Platzhalter-Rahmen für Link-Sticker (gestrichelt)
    d = ImageDraw.Draw(img)
    for x in range(260, 820, 28):
        d.line([(x, 1580), (x + 14, 1580)], fill=GOLD, width=2)
        d.line([(x, 1720), (x + 14, 1720)], fill=GOLD, width=2)
    save(img, "story_1_original-cast_LINK-STICKER-HIER.jpg")

    # 2 Umfrage-Hintergrund
    img = stage_dark(SW, SH, seed=42)
    logo(img, 210, 42)
    spaced(img, "UMFRAGE", sans(30, 700), 480, GOLD, 12)
    text_block(img, "Wie viele Musicals hast du 2026 gesehen?", serif(96, 800), cy=760, maxw=900, gold=True)
    text_block(img, "Umfrage-Sticker hier  ↓", sans(34, 600), cy=1060, color=(200, 180, 160))
    save(img, "story_2_umfrage_STICKER-HIER.jpg")

    # 3 Countdown
    img = velvet(SW, SH, seed=43)
    logo(img, 210, 42)
    spaced(img, "DER VORHANG SCHLIESST BALD", sans(30, 700), 460, GOLD, 8)
    text_block(img, "Original Cast nur noch wenige Tage.", serif(100, 800), cy=700, maxw=900, gold=True)
    text_block(img, "Countdown-Sticker hier  ↓", sans(34, 600), cy=1000, color=(230, 200, 190))
    save(img, "story_3_countdown_STICKER-HIER.jpg")


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["all"]
    if "oc" in which or "all" in which: post_original_cast()
    if "es" in which or "all" in which: post_erste_show()
    if "how" in which or "all" in which: carousel_howto()
    if "rf" in which or "all" in which: carousel_redflags()
    if "cov" in which or "all" in which: covers()
    if "st" in which or "all" in which: stories()
