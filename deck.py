#!/usr/bin/env python3
"""Build output/deck.pptx from rounds/*.md using the Sainsbury's pptx skill generator.

Usage: uv run --with python-pptx python deck.py
"""
import json
import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

import build

ROOT = Path(__file__).parent
IMG = ROOT / "assets/images"
GEN = Path.home() / ".cache/opencode/skills-sainsburys/plugins/community/skills/sainsburys-pptx/generate_pptx.py"
ORANGE, PLUM = RGBColor(0xF0, 0x6C, 0x00), RGBColor(0x7F, 0x04, 0x41)

slides, extras = [], {}  # extras: slide index -> post-processing spec


def add(slide, extra=None):
    if extra:
        extras[len(slides)] = extra
    slides.append(slide)


def main():
    r1 = build.qa_blocks(build.R / "01-general.md")
    r2 = build.qa_blocks(build.R / "02-sainsburys.md")
    r4 = build.qa_blocks(build.R / "04-music.md")
    cats = build.table_round()
    tq, ta = build.tiebreaker()

    add({"type": "title_slide", "title": "Christmas Pub Quiz", "subtitle": "Tuesday 15 December"})
    add({"type": "content", "title": "House rules", "bullets": [
        {"bold_prefix": "Phones away.", "body": " Anyone caught googling loses the round."},
        {"bold_prefix": "Table round:", "body": " 30 points, work on it all night, hand in before the speed round."},
        {"bold_prefix": "Music round:", "body": " 1 point for the title, 1 bonus point for the artist."},
        {"bold_prefix": "Quizmaster's decision is final.", "body": " Bribes accepted in mince pies."}]})
    add({"type": "section_divider", "label": "Round 1", "title": "General knowledge"})
    for i, (q, _a) in enumerate(r1, 1):
        add({"type": "blank", "title": f"Question {i}"}, {"text": q})

    add({"type": "section_divider", "label": "Round 2", "title": "Sainsbury's & Argos"})
    for i, (q, _a) in enumerate(r2, 1):
        add({"type": "blank", "title": f"Question {i}"}, {"text": q})

    add({"type": "section_divider", "label": "Round 4", "title": "Christmas music intros"})
    for i in range(1, 11):
        add({"type": "blank", "title": f"Song {i}"}, {"text": "Title + artist", "big": True})

    add({"type": "section_divider", "label": "Round 5", "title": "Speed round"})
    add({"type": "section_divider", "label": "", "title": "Answers"})

    for i, (q, a) in enumerate(r1, 1):
        add({"type": "blank", "title": f"Round 1 · Question {i}"}, {"text": q, "answer": a})
    for i, (q, a) in enumerate(r2, 1):
        add({"type": "blank", "title": f"Round 2 · Question {i}"}, {"text": q, "answer": a})
    add({"type": "table", "title": "Round 4 · Music intros",
         "headers": ["#", "Song – Artist"], "rows": [[str(i), a] for i, (_q, a) in enumerate(r4, 1)]})

    for letter, (name, items) in cats.items():
        spec = {"grid": [(f"{letter}{i}", a) for i, (_c, a, _n) in enumerate(items, 1)]}
        if letter == "A":
            spec["images"] = [IMG / f"a{i}.jpg" for i in range(1, 6)]
        elif letter == "F":
            spec["images"] = sorted(IMG.glob("f[1-5]-*-full.jpg"))
        else:
            spec["clues"] = [build.strip_md(c) for c, _a, _n in items]
        add({"type": "blank", "title": f"Table round {letter} · {name}"}, spec)

    add({"type": "blank", "title": "Tiebreaker"}, {"text": tq, "answer": ta.split(" (")[0]})
    add({"type": "title_slide", "title": "Merry Christmas!", "subtitle": "Thanks for playing"})

    js = ROOT / "output/slides.json"
    js.write_text(json.dumps(slides, indent=1))
    out = ROOT / "output/deck.pptx"
    subprocess.run(["python", str(GEN), "--output", str(out), "--content", str(js)], check=True)
    js.unlink()
    post_process(out)
    print(f"Built {out} ({len(slides)} slides)")


def textbox(slide, text, left, top, width, height, size, colour=None, bold=False):
    tf = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height)).text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text, r.font.size, r.font.bold = text, Pt(size), bold
    if colour:
        r.font.color.rgb = colour


def post_process(path):
    prs = Presentation(path)
    for idx, spec in extras.items():
        s = prs.slides[idx]
        if "text" in spec:
            textbox(s, spec["text"], 0.6, 1.6 if not spec.get("big") else 2.2, 9.8, 2, 40 if spec.get("big") else 28, bold=True)
        if "answer" in spec:
            textbox(s, spec["answer"], 0.6, 4.0, 9.8, 1.2, 32, ORANGE, bold=True)
        if "grid" in spec:
            w, gap = 1.9, 0.15
            for i, (label, ans) in enumerate(spec["grid"]):
                x = 0.37 + i * (w + gap)
                if spec.get("images"):
                    s.shapes.add_picture(str(spec["images"][i]), Inches(x), Inches(1.3), width=Inches(w))
                    # keep pictures from overlapping the answers
                    pic = s.shapes[-1]
                    if pic.height > Inches(2.6):
                        ratio = Inches(2.6) / pic.height
                        pic.height, pic.width = Inches(2.6), int(pic.width * ratio)
                else:
                    textbox(s, spec["clues"][i], x, 1.5, w, 2, 22 if label.startswith("D") else 16, bold=True)
                textbox(s, label, x, 4.0, w, 0.4, 12, PLUM, bold=True)
                textbox(s, ans, x, 4.4, w, 1.4, 16, ORANGE, bold=True)
    prs.save(path)


if __name__ == "__main__":
    main()
