#!/usr/bin/env python3
"""Build output/deck.pptx (Christmas theme) from rounds/*.md.

Usage: uv run --with python-pptx python deck.py
"""
import random
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import build

ROOT = Path(__file__).parent
IMG = ROOT / "assets/images"
GREEN, RED = RGBColor(0x0B, 0x3D, 0x2E), RGBColor(0xA4, 0x10, 0x1E)
GOLD, WHITE, SNOW = RGBColor(0xF2, 0xC1, 0x4E), RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0xD8, 0xE8, 0xE0)
TITLE_FONT, BODY_FONT = "Georgia", "Arial"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
rng = random.Random(15)


def text(slide, s, left, top, width, height, size, colour=WHITE, bold=False, font=BODY_FONT,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    tf = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height)).text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text, r.font.size, r.font.bold, r.font.name = s, Pt(size), bold, font
    r.font.color.rgb = colour
    return tf


def new_slide(bg=GREEN, snow=True):
    s = prs.slides.add_slide(BLANK)
    fill = s.background.fill
    fill.solid()
    fill.fore_color.rgb = bg
    if snow:  # scattered snowflakes around the edges
        for _ in range(14):
            x, y = rng.uniform(0.1, W - 0.6), rng.choice([rng.uniform(0, 0.9), rng.uniform(H - 1.0, H - 0.4)])
            text(s, "❄", x, y, 0.6, 0.6, rng.randint(14, 30), SNOW)
    # gold ribbon along the bottom
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Inches(H - 0.18), Inches(W), Inches(0.18))
    bar.fill.solid(); bar.fill.fore_color.rgb = GOLD; bar.line.fill.background()
    return s


def heading(s, t):
    text(s, t, 0.6, 0.9, W - 1.2, 0.9, 36, GOLD, True, TITLE_FONT)


def big_slide(title, sub="", bg=RED, deco="★"):
    s = new_slide(bg)
    text(s, deco, 0, 1.2, W, 1.0, 54, GOLD)
    text(s, title, 0.8, 2.3, W - 1.6, 1.8, 60, WHITE, True, TITLE_FONT)
    if sub:
        text(s, sub, 0.8, 4.2, W - 1.6, 1.0, 28, GOLD, font=TITLE_FONT)


def question(title, q, answer=None):
    s = new_slide()
    heading(s, title)
    text(s, q, 1.0, 2.0, W - 2.0, 2.6, 34, WHITE, True)
    if answer:
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.5), Inches(4.9), Inches(W - 5), Inches(1.1))
        box.fill.solid(); box.fill.fore_color.rgb = RED; box.line.color.rgb = GOLD
        text(s, "🎁  " + answer, 2.5, 4.9, W - 5, 1.1, 32, GOLD, True)


def grid(title, items, images=None, clues=None):
    s = new_slide(snow=False)
    heading(s, title)
    w, gap = 2.3, 0.18
    x0 = (W - (5 * w + 4 * gap)) / 2
    for i, (label, ans) in enumerate(items):
        x = x0 + i * (w + gap)
        if images:
            pic = s.shapes.add_picture(str(images[i]), Inches(x), Inches(2.0), width=Inches(w))
            if pic.height > Inches(2.6):
                r = Inches(2.6) / pic.height
                pic.height, pic.width = Inches(2.6), int(pic.width * r)
                pic.left = int(Inches(x) + (Inches(w) - pic.width) / 2)
        else:
            text(s, clues[i], x, 2.0, w, 2.4, 26 if label.startswith("D") else 18, WHITE, True)
        text(s, label, x, 4.8, w, 0.4, 16, SNOW, True)
        text(s, ans, x, 5.2, w, 1.5, 20, GOLD, True, anchor=MSO_ANCHOR.TOP)


def main():
    r1 = build.qa_blocks(build.R / "01-general.md")
    r2 = build.qa_blocks(build.R / "02-sainsburys.md")
    r4 = build.qa_blocks(build.R / "04-music.md")
    average = [
        tuple(line.split(". ", 1)[1].rsplit(" - ", 1))
        for line in (build.R / "06-distinctly_average.md").read_text().splitlines()
        if line.strip()
    ]
    cats = build.table_round()
    tq, ta = build.tiebreaker()

    big_slide("Christmas Pub Quiz", "Tuesday 15 December", deco="🎄")
    s = new_slide()
    heading(s, "House rules")
    rules = ["📵  Phones away. Anyone caught googling loses the round.",
             "📝  Table round: 30 points, work on it all night, hand in before the speed round.",
             "🎵  Music round: 1 point for the title, 1 bonus point for the artist.",
             "🥧  Quizmaster's decision is final. Bribes accepted in mince pies."]
    for i, r in enumerate(rules):
        text(s, r, 1.2, 2.0 + i * 1.0, W - 2.4, 0.9, 26, WHITE, align=PP_ALIGN.LEFT)

    big_slide("Round 1", "General knowledge")
    for i, (q, _a) in enumerate(r1, 1):
        question(f"Question {i}", q)
    big_slide("Round 2", "Distinctly Average")
    for i, (q, _a) in enumerate(average, 1):
        question(f"Question {i}", q)
    big_slide("Round 3", "Sainsbury's & Argos")
    for i, (q, _a) in enumerate(r2, 1):
        question(f"Question {i}", q)
    big_slide("Round 5", "Christmas music intros", deco="🎵")
    for i in range(1, 11):
        s = new_slide()
        text(s, "🔔", 0, 1.5, W, 1.2, 60, GOLD)
        text(s, f"Song {i}", 0, 2.8, W, 1.5, 80, WHITE, True, TITLE_FONT)
        text(s, "Title + artist", 0, 4.4, W, 0.8, 28, GOLD, font=TITLE_FONT)
    big_slide("Round 6", "Speed round", deco="⏱")
    big_slide("Answers", "Swap sheets with the team next to you", deco="🎁")

    for i, (q, a) in enumerate(r1, 1):
        question(f"Round 1 · Question {i}", q, a)
    for i, (q, a) in enumerate(average, 1):
        question(f"Round 2 · Question {i}", q, a)
    for i, (q, a) in enumerate(r2, 1):
        question(f"Round 3 · Question {i}", q, a)
    s = new_slide(snow=False)
    heading(s, "Round 5 · Music intros")
    for i, (_q, a) in enumerate(r4):
        col, row = divmod(i, 5)
        text(s, f"{i + 1}.  {a}", 0.7 + col * 6.1, 2.0 + row * 0.95, 5.9, 0.9, 20, WHITE, align=PP_ALIGN.LEFT)

    for letter, (name, items) in cats.items():
        labelled = [(f"{letter}{i}", a) for i, (_c, a, _n) in enumerate(items, 1)]
        if letter == "A":
            grid(f"Round 4 · Table round {letter} · {name}", labelled, images=[IMG / f"a{i}.jpg" for i in range(1, 6)])
        elif letter == "F":
            grid(f"Round 4 · Table round {letter} · {name}", labelled, images=sorted(IMG.glob("f[1-5]-*-full.jpg")))
        else:
            grid(f"Round 4 · Table round {letter} · {name}", labelled, clues=[build.strip_md(c) for c, _a, _n in items])

    question("Tiebreaker", tq, ta.split(" (")[0])
    big_slide("Merry Christmas!", "Thanks for playing", deco="🎅")

    out = ROOT / "output/deck.pptx"
    prs.save(out)
    print(f"Built {out} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
