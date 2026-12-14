import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

import build
import deck


class DeckRoundOrderTest(unittest.TestCase):
    def test_distinctly_average_is_round_two_with_questions_and_answers(self):
        with tempfile.TemporaryDirectory() as directory:
            original_root = deck.ROOT
            try:
                deck.ROOT = Path(directory)
                (deck.ROOT / "output").mkdir()
                deck.main()
                presentation = Presentation(deck.ROOT / "output/deck.pptx")
            finally:
                deck.ROOT = original_root

        slides = [
            "\n".join(shape.text for shape in slide.shapes if shape.has_text_frame)
            for slide in presentation.slides
        ]
        round_titles = [
            slide for slide in slides
            if any(f"Round {number}\n" in slide for number in range(1, 7))
            and "Question" not in slide
        ]
        self.assertEqual(len(round_titles), 5)
        for slide, label in zip(round_titles, [
            "Round 1\nGeneral knowledge",
            "Round 2\nDistinctly Average",
            "Round 3\nTable round",
            "Round 4\nChristmas music intros",
            "Round 5\nSpeed round",
        ]):
            self.assertIn(label, slide)

        for question, answer in [
            ("How many Sainsbury's stores are there?", "1573"),
            ("What is the height (in cm) of the tallest man ever?", "272"),
            ("most ever Christmas lights", "601,736"),
            ("how far away is Voyager 1", "25.9 billion"),
        ]:
            self.assertEqual(sum(question in slide for slide in slides), 2)
            self.assertTrue(any(question in slide and answer in slide for slide in slides))
        self.assertFalse(any("John James and Mary Ann Sainsbury" in slide for slide in slides))
        self.assertFalse(any("Sainsbury's & Argos" in slide for slide in slides))
        self.assertTrue(any("Round 3 · Table round" in slide for slide in slides))
        self.assertTrue(any("Round 4 · Music intros" in slide for slide in slides))

    def test_answer_sheets_include_four_distinctly_average_answers(self):
        with tempfile.TemporaryDirectory() as directory:
            original_out = build.OUT
            try:
                build.OUT = Path(directory)
                build.main()
                sheets = (build.OUT / "answer-sheets.html").read_text()
            finally:
                build.OUT = original_out

        self.assertIn("Round 2: Distinctly Average", sheets)
        self.assertNotIn("Sainsbury", sheets)
        average_page = sheets.split("Round 2: Distinctly Average", 1)[1].split("</div><div class='page'>", 1)[0]
        self.assertEqual(average_page.count("<tr>"), 4)
        self.assertIn("Score: ______ / 4", average_page)
        self.assertIn("Round 3: Christmas Table Round", sheets)
        table_pages = sheets.split("Round 3: Christmas Table Round", 1)[1].split("Round 4: Christmas music intros", 1)[0]
        self.assertEqual(table_pages.count("<div class='ans'></div>"), 30)
        self.assertIn("../assets/images/a1.jpg", table_pages)
        self.assertIn("Round 4: Christmas music intros", sheets)
        self.assertIn("Round 5: Speed round", sheets)

    def test_quizmaster_script_matches_the_rounds_and_printing_materials(self):
        with tempfile.TemporaryDirectory() as directory:
            original_out = build.OUT
            try:
                build.OUT = Path(directory)
                build.main()
                script = (build.OUT / "script.md").read_text()
            finally:
                build.OUT = original_out

        self.assertTrue("Round 2: Distinctly Average" in script)
        self.assertTrue("## Round 2 – Distinctly Average" in script)
        self.assertFalse("Sainsbury's & Argos" in script)
        self.assertFalse("John James and Mary Ann Sainsbury" in script)
        for question, answer in [
            ("How many Sainsbury's stores are there?", "1573"),
            ("height (in cm) of the tallest man ever?", "272"),
            ("most ever Christmas lights", "601,736"),
            ("how far away is Voyager 1", "25.9 billion"),
        ]:
            self.assertTrue(any(question in line for line in script.splitlines()))
            self.assertIn(f"→ *{answer}*", script)
        self.assertTrue("included in the answer sheets" in script)
        self.assertFalse("Print one table round handout" in script)


if __name__ == "__main__":
    unittest.main()
