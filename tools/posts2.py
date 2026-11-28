"""Welle 2: Bingo, Entweder/Oder, Stage-Door-Knigge, Streitfrage, Stories."""
import os
from PIL import Image, ImageDraw
from brand import *

OUT = "/home/claude/ig/out2/"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
SW, SH = 1080, 1920


def save(img, name):
    img.convert("RGB").save(OUT + name, quality=95)
    print("ok", name)


def cell_text(img, box, text, f, color):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    lines = wrap(text, f, (x1 - x0) - 16, d)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.05)
    y = y0 + ((y1 - y0) - lh * len(lines)) / 2
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text((x0 + ((x1 - x0) - tw) / 2, y), ln, font=f, fill=color)
        y += lh


# ---------- Musical-Bingo ----------
def bingo():
    items = [
        "Dieselbe Show 3× gesehen", "Bei der Ouvertüre geweint", "Stage Door bei Minusgraden", "Programmhefte gesammelt", "Für eine Show verreist",
        "Cover gesehen & begeistert", "Ganzen Cast auswendig", "Mitgesungen (leise!)", "Lieblingsplatz im Theater", "Derniere besucht",
        "Merch für über 50 €", "Standing Ovations angeführt", "MyCastLith", "Cast-Aushang fotografiert", "Ticket noch aufbewahrt",
        "Premiere erlebt", "Am Tag 2 Shows", "Autogramm ergattert", "Rang statt Parkett, egal!", "Soundtrack auf Dauerschleife",
        "Sitznachbar bekehrt", "Fan-Freunde online gefunden", "Alternate als Favorit", "Nachts Tickets gekauft", "„Nur noch eine Show“ gesagt",
    ]
    img = velvet(W, H, seed=101)
    frame(img)
    spaced(img, "MARKIER, WAS DU SCHON HAST", sans(26, 700), 128, GOLD, 7)
    text_block(img, "Musical-Bingo", serif(92, 800), cy=215, gold=True)
    gx0, gy0, cs, gap = 95, 300, 172, 6
    d = ImageDraw.Draw(img)
    f = sans(20, 600)
    for i, t in enumerate(items):
        r, c = divmod(i, 5)
        x, y = gx0 + c * (cs + gap), gy0 + r * (cs + gap)
        box = (x, y, x + cs, y + cs)
        if t == "MyCastLith":
            g = gold_fill(cs, cs)
            m = Image.new("L", (cs, cs), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, cs - 1, cs - 1], radius=14, fill=255)
            img.paste(g, (x, y), m)
            cell_text(img, (x, y + 30, x + cs, y + 100), "FREI-", serif(30, 800), INK)
            cell_text(img, (x, y + 80, x + cs, y + 150), "FELD", serif(30, 800), INK)
            star(d, x + cs / 2, y + 30, 12, INK)
        else:
            d.rounded_rectangle(box, radius=14, fill=(30, 6, 12), outline=GOLD_DARK, width=2)
            cell_text(img, box, t, f, CREAM)
    text_block(img, "Wie viele hast du? Zahl in die Kommentare.", serif_i(38, 500), cy=1235, color=GOLD_LIGHT)
    save(img, "11_musical-bingo.jpg")


# ---------- Entweder/Oder ----------
def this_or_that():
    pairs = [
        ("Parkett", "Rang"),
        ("Erstbesetzung", "Cover-Überraschung"),
        ("Stage Door", "Direkt nach Hause"),
        ("Premiere", "Derniere"),
        ("Programmheft", "Merch-Shirt"),
        ("Neue Show", "Lieblingsshow zum 5. Mal"),
    ]
    n = len(pairs) + 2
    img = velvet(W, H, seed=111)
    frame(img)
    spaced(img, "MUSICAL-EDITION", sans(28, 700), 200, GOLD, 9)
    text_block(img, "Dieses oder das?", serif(110, 800), cy=520, maxw=900, gold=True)
    ornament_line(img, 720)
    text_block(img, "Entscheide dich. Keine Ausreden.\nAntworten in die Kommentare: 1A, 2B …", sans(36, 500),
               cy=860, maxw=860, color=CREAM, spacing=1.35)
    text_block(img, "Wisch nach links  →", sans(34, 600), cy=1100, color=GOLD_LIGHT)
    spaced(img, f"1/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
    save(img, "12_karussell-dieses-oder-das_1.jpg")
    for i, (a, b) in enumerate(pairs, 1):
        img = stage_dark(W, H, seed=120 + i)
        frame(img)
        spaced(img, f"RUNDE {i}", sans(28, 700), 150, GOLD, 9)
        d = ImageDraw.Draw(img)
        for j, (lab, txt, y0) in enumerate([("A", a, 230), ("B", b, 760)]):
            box = (110, y0, W - 110, y0 + 400)
            if j == 0:
                g = gold_fill(box[2] - box[0], box[3] - box[1])
                m = Image.new("L", g.size, 0)
                ImageDraw.Draw(m).rounded_rectangle([0, 0, g.size[0] - 1, g.size[1] - 1], radius=30, fill=255)
                img.paste(g, (box[0], box[1]), m)
                col, labcol = INK, WINE
            else:
                d.rounded_rectangle(box, radius=30, fill=WINE, outline=GOLD, width=3)
                col, labcol = CREAM, GOLD_LIGHT
            cell_text(img, (box[0], box[1] + 20, box[2], box[1] + 120), lab, serif(70, 800), labcol)
            cell_text(img, (box[0] + 30, box[1] + 110, box[2] - 30, box[3] - 30), txt, serif(70, 800), col)
        text_block(img, "oder", serif_i(56, 500), cy=700, color=GOLD_LIGHT)
        spaced(img, f"{i+1}/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
        save(img, f"12_karussell-dieses-oder-das_{i+1}.jpg")
    img = velvet(W, H, seed=119)
    frame(img)
    text_block(img, "Und? Wie hast du gewählt?", serif(86, 800), cy=420, maxw=880, gold=True)
    text_block(img, "Schreib deine Antworten in die Kommentare – z. B. 1A 2B 3A 4A 5B 6B.\nWir finden deinen Musical-Zwilling.",
               sans(36, 500), cy=700, maxw=860, color=CREAM, spacing=1.35)
    pill(img, "FOLGEN FÜR RUNDE 2", 960, sans(32, 700))
    logo(img, 1130, 38)
    spaced(img, f"{n}/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
    save(img, f"12_karussell-dieses-oder-das_{n}.jpg")


# ---------- Stage-Door-Knigge ----------
def knigge():
    rules = [
        ("Geduld ist alles.", "Darsteller:innen kommen erst nach Abschminken & Umziehen. Das kann dauern – und ist okay."),
        ("Stift & Programmheft bereit.", "Aufgeschlagen, Stift ohne Kappe. So geht's für alle schneller."),
        ("Erst fragen, dann Foto.", "Ein freundliches „Darf ich?“ – und ein „Nein“ wird akzeptiert."),
        ("Kurz und herzlich.", "Ein ehrliches Kompliment zur Rolle bleibt mehr hängen als ein langer Monolog."),
        ("Kein Drängeln.", "Wer zuerst da war, ist zuerst dran. Rücksicht macht den Stage Door schön."),
        ("Nicht jede:r kommt raus.", "Nach Doppelvorstellungen oder bei Krankheit: Verständnis zeigen."),
        ("Festhalten!", "Autogramm, Foto, Gefühl – trag den Abend ein, solange er noch warm ist."),
    ]
    n = len(rules) + 2
    img = velvet(W, H, seed=131)
    frame(img)
    spaced(img, "SPEICHERN FÜR DEN NÄCHSTEN ABEND", sans(26, 700), 200, GOLD, 6)
    text_block(img, "Der Stage-Door-Knigge", serif(104, 800), cy=520, maxw=880, gold=True)
    ornament_line(img, 730)
    text_block(img, "7 Regeln, damit alle einen schönen Abend haben.", sans(38, 500), cy=850, maxw=820, color=CREAM)
    text_block(img, "Wisch nach links  →", sans(34, 600), cy=1100, color=GOLD_LIGHT)
    spaced(img, f"1/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
    save(img, "13_karussell-stage-door-knigge_1.jpg")
    for i, (t, b) in enumerate(rules, 1):
        img = stage_dark(W, H, seed=140 + i)
        frame(img)
        spaced(img, f"REGEL {i}", sans(30, 700), 200, GOLD, 10)
        text_block(img, str(i), serif(260, 800), cy=420, gold=True)
        text_block(img, t, serif(78, 800), cy=700, maxw=860, color=CREAM)
        ornament_line(img, 830)
        text_block(img, b, sans(38, 500), top=890, maxw=820, color=(235, 220, 200), spacing=1.35)
        spaced(img, f"{i+1}/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
        save(img, f"13_karussell-stage-door-knigge_{i+1}.jpg")
    img = velvet(W, H, seed=139)
    frame(img)
    text_block(img, "Welche Regel fehlt noch?", serif(90, 800), cy=430, maxw=880, gold=True)
    text_block(img, "Schreib sie in die Kommentare –\nund schick das deiner Stage-Door-Begleitung.",
               sans(38, 500), cy=700, maxw=860, color=CREAM, spacing=1.35)
    pill(img, "SPEICHERN NICHT VERGESSEN", 960, sans(30, 700))
    logo(img, 1130, 38)
    spaced(img, f"{n}/{n}", sans(24, 600), 1262, GOLD_DARK, 4)
    save(img, f"13_karussell-stage-door-knigge_{n}.jpg")


# ---------- Streitfrage ----------
def streitfrage():
    img = stage_dark(W, H, seed=151)
    frame(img)
    spaced(img, "UNPOPULAR OPINION", sans(30, 700), 180, GOLD, 10)
    text_block(img, "Welches Musical ist total überbewertet?", serif(96, 800), cy=520, maxw=900, gold=True)
    ornament_line(img, 780)
    text_block(img, "Und welches wird völlig unterschätzt?", serif_i(52, 500), cy=880, maxw=880, color=CREAM)
    text_block(img, "Ehrlich sein. Wir urteilen nicht. (Doch, ein bisschen.)", sans(32, 500), cy=1040, maxw=860,
               color=(220, 200, 185))
    logo(img, 1185, 38)
    save(img, "14_streitfrage-ueberbewertet.jpg")


# ---------- Stories: Dieses oder das ----------
def stories():
    qs = [("Parkett oder Rang?", "Umfrage-Sticker hier  ↓"),
          ("Erstbesetzung oder Cover-Überraschung?", "Umfrage-Sticker hier  ↓"),
          ("Wie viele Shows hast du schon für 2027 gebucht?", "Schieberegler-Sticker hier  ↓")]
    for i, (q, hint) in enumerate(qs, 1):
        img = velvet(SW, SH, seed=160 + i) if i % 2 else stage_dark(SW, SH, seed=160 + i)
        logo(img, 210, 42)
        spaced(img, "DIESES ODER DAS?" if i < 3 else "EHRLICHE FRAGE", sans(30, 700), 470, GOLD, 9)
        text_block(img, q, serif(100, 800), cy=760, maxw=900, gold=True)
        text_block(img, hint, sans(34, 600), cy=1100, color=(225, 205, 190))
        save(img, f"story_{i+3}_dieses-oder-das_STICKER-HIER.jpg")


if __name__ == "__main__":
    bingo(); this_or_that(); knigge(); streitfrage(); stories()
