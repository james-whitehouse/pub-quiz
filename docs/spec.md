# Team Christmas Pub Quiz – Spec

- **Date:** Tue 15 Dec 2026, in person, ~1 hour
- **Approach:** one question bank in `rounds/*.md` (the master copy); outputs are built from it into `output/`
- **Question sources:** written fresh, using public web sources (see `docs/sources.md`) as inspiration and for fact-checking. No internal Confluence quizzes.

## Rounds

| # | Round | Delivery | Qs | ~Time |
|---|-------|----------|----|-------|
| 1 | General knowledge | Quizmaster script + answer key | 10 | 10 min |
| 2 | Sainsbury's & Argos | Slide deck | 10 | 10 min |
| 3 | Table round: 6 categories × 5 (film stills, dingbats, anagrams, emoji, missing vowels, close-ups) | A4 handout, worked on throughout; collected before round 5 | 30 | runs alongside |
| 4 | Christmas music intros | Slides + audio (clips or live Spotify) | 10 | 10 min |
| 5 | Speed round | `output/speed-round.html`, 2-min timer + reveal | 20 | 5 min |
| – | Tiebreaker | Closest numeric answer wins | 1 | – |

Marking breaks between rounds (swap sheets with the next team).

## Question file format (`rounds/NN-name.md`)

```
## Q1
**Q:** question text
**A:** answer (accept: alternatives)
**Notes:** source / verify flag / image or audio file
```

Mark any fact that is uncertain with `VERIFY`.

## Outputs (`output/`)
- `deck.pptx`: Sainsbury's-branded (sainsburys-pptx skill), covering rounds 2–4 and the answer reveals
- `script.md`: quizmaster running order, round 1 questions, all answers
- `answer-sheets.pdf/.md`: one per team per round
- `table-round`: round 3 handout on double-sided A4
- `speed-round.html`: offline, single file
- `tally.md`: scoring grid
