import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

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
            and "Table round" not in slide
        ]
        self.assertEqual(len(round_titles), 5)
        for slide, label in zip(round_titles, [
            "Round 1\nGeneral knowledge",
            "Round 2\nDistinctly Average",
            "Round 3\nSainsbury's & Argos",
            "Round 5\nChristmas music intros",
            "Round 6\nSpeed round",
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
        self.assertTrue(any("Round 3 · Question 1" in slide for slide in slides))
        self.assertTrue(any("Round 4 · Table round" in slide for slide in slides))
        self.assertTrue(any("Round 5 · Music intros" in slide for slide in slides))


if __name__ == "__main__":
    unittest.main()
