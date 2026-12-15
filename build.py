#!/usr/bin/env python3
"""Build printable outputs from rounds/*.md.

Usage: python3 build.py
Writes: output/table-round.html, output/answer-sheets.html, output/tally.html, output/script.md
Print the HTML files from a browser (A4, margins default, background graphics on).
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
R = ROOT / "rounds"
OUT = ROOT / "output"
IMG = "../assets/images"
TEAMS = 8  # rows on the tally sheet


def qa_blocks(path):
    """Rounds 1, 2, 4: '## Qn' blocks with optional **Q:** and **A:** lines."""
    text = path.read_text()
    text = text.split("# Tiebreaker")[0].split("## Reserve")[0]
    out = []
    for block in re.split(r"^## Q\d+\s*$", text, flags=re.M)[1:]:
        q = re.search(r"\*\*Q:\*\*\s*(.+)", block)
        a = re.search(r"\*\*A:\*\*\s*(.+)", block)
        out.append((q.group(1).strip() if q else "", a.group(1).strip() if a else ""))
    return out


def numbered(text):
    """'N. question – **answer** (notes)' lines."""
    return [(m.group(1).strip(), m.group(2).strip(), m.group(3).strip())
            for m in re.finditer(r"^\d+\.\s*(.+?)\s+–\s+\*\*(.+?)\*\*(.*)$", text, flags=re.M)]


def distinctly_average():
    return [
        tuple(line.split(". ", 1)[1].rsplit(" - ", 1))
        for line in (R / "06-distinctly_average.md").read_text().splitlines()
        if line.strip()
    ]


def table_round():
    text = (R / "03-table-round.md").read_text()
    cats = {}
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        title, body = part.split("\n", 1)
        cats[title[0]] = (title.split("–", 1)[1].strip(), numbered(body))
    return cats


def tiebreaker():
    text = (R / "04-music.md").read_text().split("# Tiebreaker")[1]
    q = re.search(r"\*\*Q:\*\*\s*(.+)", text).group(1)
    a = re.search(r"\*\*A:\*\*\s*(.+)", text).group(1)
    return q, a


def strip_md(s):
    return re.sub(r"[*`]", "", s)


# ---------- Table round handout ----------
# Dingbat clues need custom layout, so they're defined here by position (matches rounds/03 order).
DINGBATS = [
    '<div class="db mono">ABCDEFGHIJKMNOPQRSTUVWXYZ</div>',
    '<div class="db stack"><b>MISTLETOE</b><span>kiss</span></div>',
    '<div class="db big">MANAWAYGER</div>',
    '<div class="db"><span style="font-size:7pt">bethlehem</span></div>',
    '<div class="db spaced">C&nbsp;H&nbsp;R&nbsp;I&nbsp;S&nbsp;T&nbsp;M</div>',
]
TEXT_CLUE = re.compile(r"^`?(.+?)`?$")

CSS = """
@page { size: A4; margin: 15mm; }
* { box-sizing: border-box; }
html, body { width: 100%; } body { max-width: 170mm; margin: 0 auto !important; zoom: 0.92; font-family: Arial, Helvetica, sans-serif; color: #222; margin: 0; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
h1 { color: #A4101E; margin: 0 0 2mm; font-size: 22pt; font-family: Georgia, serif; text-align: center; }
h2 { background: #0B3D2E; color: #F2C14E; font-family: Georgia, serif; border-bottom: 2px solid #A4101E; padding: 1.5mm 3mm; font-size: 12pt; margin: 4mm 0 2mm; }
.team { border: 2px dashed #A4101E; padding: 2mm 3mm; font-size: 12pt; margin-bottom: 2mm; }
.grid5 { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 3mm; }
.cell { border: 1px solid #ccc; padding: 1.5mm; min-width: 0; overflow: hidden; display: flex; flex-direction: column; }
.cell img { width: 100%; height: 42mm; object-fit: contain; background: #fff; }
.films { display: flex; flex-wrap: wrap; justify-content: center; gap: 3mm; }
.films .cell { width: calc((100% - 6mm) / 3); }
.films .cell img { height: 52mm; }
.cell img.sq { object-fit: cover; }
.num { font-weight: bold; color: #A4101E; font-size: 9pt; }
.ans { border-bottom: 1px solid #999; height: 8mm; margin-top: 1.5mm; }
.clue { min-height: 16mm; display: flex; align-items: center; justify-content: center; text-align: center;
        font-weight: bold; font-size: 11pt; }
.emoji { font-size: 22pt; font-weight: normal; }
.db { text-align: center; }
.db.mono { font-family: Courier, monospace; font-size: 5.6pt; word-break: break-all; }
.db.stack b { display: block; } .db.stack span { display: block; font-size: 8pt; }
.db.big b { font-weight: normal; }
.db.spaced { letter-spacing: 1px; }
table { border-collapse: collapse; width: 100%; }
td, th { border: 1px solid #999; padding: 2mm; font-size: 11pt; }
th { background: #0B3D2E; color: #F2C14E; }
.small { font-size: 9pt; color: #555; }
"""


def page(title, body):
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>"


def build_handout(cats):
    def section(letter, render, grid="grid5"):
        name, items = cats[letter]
        cells = "".join(
            f"<div class='cell'><span class='num'>{letter}{i}</span>{render(i, clue)}<div class='ans'></div></div>"
            for i, (clue, _ans, _n) in enumerate(items, 1))
        return f"<h2>★ {letter} · {html.escape(name)}</h2><div class='{grid}'>{cells}</div>"

    def clue_text(i, c):
        return f"<div class='clue'>{html.escape(strip_md(c))}</div>"

    img = lambda prefix: (lambda i, c: f"<img src='{IMG}/{prefix}{i}.jpg' alt=''>")
    f_files = sorted(p.name for p in (ROOT / "assets/images").glob("f[1-5]-*.jpg") if "-full" not in p.name)
    front = (
        "<div class='page'><h1>❄ 🎄 Round 3: Christmas Table Round 🎄 ❄</h1>"
        "<div class='team'>Team name: ____________________________________</div>"
        "<p class='small'>Work on this throughout the quiz. 30 points. Handed in before the speed round.</p>"
        + section("A", img("a"), grid="films")
        + section("B", lambda i, c: f"<div class='clue'>{DINGBATS[i - 1]}</div>")
        + section("C", clue_text)
        + "</div>"
    )
    back = (
        "<div class='page'>"
        + section("D", lambda i, c: f"<div class='clue emoji'>{c}</div>")
        + section("E", clue_text)
        + section("F", lambda i, c: f"<img class='sq' src='{IMG}/{f_files[i - 1]}' alt=''>")
        + "<p class='small'>A: Christmas films · B: Christmas dingbats (songs and phrases) · C: Christmas song anagrams · "
          "D: Christmas films and songs · E: Christmas dinner, missing vowels · F: What is it?</p></div>"
    )
    (OUT / "table-round.html").write_text(page("Table round", front + back))


def build_answer_sheets(sheets):
    """Each sheet is a list of rounds printed on one page: (num, name, rows[, max score])."""
    pages = []
    for sheet in sheets:
        parts = []
        for num, name, n, *maxpts in sheet:
            total = maxpts[0] if maxpts else n
            rows = "".join(f"<tr><td style='width:12mm'>{i}</td><td style='height:9.5mm'></td></tr>" for i in range(1, n + 1))
            parts.append(f"<h1>Round {num}: {html.escape(name)}</h1>"
                         f"<table>{rows}</table><p class='small'>Score: ______ / {total}</p>")
        pages.append("<div class='page'><div class='team'>Team name: ____________________________________</div>"
                     + "".join(parts) + "</div>")
    (OUT / "answer-sheets.html").write_text(page("Answer sheets", "".join(pages)))


def build_tally(cols):
    head = "".join(f"<th>{c}</th>" for c in ["Team"] + cols + ["Total"])
    rows = "".join("<tr>" + "<td style='height:12mm'></td>" * (len(cols) + 2) + "</tr>" for _ in range(TEAMS))
    tq, _ = tiebreaker()
    body = (f"<div class='page'><h1>Scores</h1><table><tr>{head}</tr>{rows}</table>"
            f"<p><b>Tiebreaker:</b> {html.escape(tq)}</p></div>")
    (OUT / "tally.html").write_text(page("Tally", body))


def build_script(r1, r2, cats, r4, r5):
    tq, ta = tiebreaker()
    L = ["# Quizmaster script – Christmas Pub Quiz, Tue 15 Dec", "",
         "Generated by `build.py` from `rounds/*.md`. Edit the rounds, then re-run.", "",
         "## Before you start",
         "- Print one table round handout (`table-round.pdf`, double-sided) and one set of answer sheets per team, plus the tally sheet.",
         "- Open the deck and `speed-round.html` on the presenting laptop. Test the speaker.",
         "", "## Running order (~60 min)",
         "| Time | What |", "|---|---|",
         "| 0:00 | Welcome, teams, hand out table round sheets |",
         "| 0:05 | Round 1: General knowledge (read aloud) |",
         "| 0:15 | Round 2: Distinctly Average (deck) |",
         "| 0:25 | Swap and mark rounds 1–2 |",
         "| 0:30 | Round 4: Christmas music intros (deck + audio) |",
         "| 0:40 | Collect table round sheets. Round 5: Speed round (`speed-round.html`) |",
         "| 0:45 | Mark rounds 4–5; reveal table round answers (deck) |",
         "| 0:55 | Scores, tiebreaker if needed, winners |",
         "", "**Welcome:** Teams of up to 6. Phones away. Table round sheet is yours all night: 30 points, hand it in before the speed round. Quizmaster's decision is final.", ""]

    L += ["## Round 1 – General knowledge (read each question twice)", ""]
    for i, (q, a) in enumerate(r1, 1):
        L += [f"**{i}.** {q}  ", f"→ *{a}*", ""]

    L += ["## Round 2 – Distinctly Average (questions on the deck)", ""]
    for i, (q, a) in enumerate(r2, 1):
        L += [f"**{i}.** {q}<br>", f"→ *{a}*", ""]

    L += ["## Round 4 – Christmas music intros", "",
          "Play about 5 seconds of each intro, twice. 1 point for the title, 1 bonus point for the artist (20 max).", ""]
    for i, (_q, a) in enumerate(r4, 1):
        L += [f"{i}. {a}"]
    L += [""]

    L += ["## Round 5 – Speed round", "",
          "Open `speed-round.html`, press F then Space. Answers: press R, then → through them.", ""]
    for i, (q, a, _n) in enumerate(r5, 1):
        L += [f"{i}. {q} → *{a}*"]
    L += [""]

    L += ["## Round 3 – Table round answers", ""]
    for letter, (name, items) in cats.items():
        L += [f"**{letter} – {name}**", ""]
        for i, (clue, a, note) in enumerate(items, 1):
            L += [f"- {letter}{i}: **{a}**{note}"]
        L += [""]

    L += ["## Tiebreaker", "", f"{tq}  ", f"→ *{ta}*", ""]
    (OUT / "script.md").write_text("\n".join(L))


def main():
    r1 = qa_blocks(R / "01-general.md")
    r2 = distinctly_average()
    r4 = qa_blocks(R / "04-music.md")
    r5 = numbered((R / "05-speed.md").read_text())
    cats = table_round()
    assert len(r1) == 10 and len(r2) == 4 and len(r4) == 10 and len(r5) == 20, (len(r1), len(r2), len(r4), len(r5))
    assert sorted(cats) == list("ABCDEF") and all(len(v[1]) == 5 for v in cats.values())
    build_handout(cats)
    build_answer_sheets([[(1, "General knowledge", 10), (2, "Distinctly Average", 4)],
                         [(4, "Christmas music intros (title + artist)", 10, 20)],
                         [(5, "Speed round", 20)]])
    build_tally(["R1", "R2", "R3 Table", "R4 Music", "R5 Speed"])
    build_script(r1, r2, cats, r4, r5)
    print("Built: table-round.html, answer-sheets.html, tally.html, script.md")


if __name__ == "__main__":
    main()
