"""Checks for the pixel analysis and comparison code. These do not call the model."""
import sys
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from seeforme.agent import analyze, enhance, similarity  # noqa: E402


class CheckTests(unittest.TestCase):
    def flags(self, name):
        return analyze(Image.open(ROOT / "examples" / name))["flags"]

    def test_clear_label_has_no_flags(self):
        self.assertEqual(self.flags("01_medicine_label.png"), [])

    def test_dark_screen_is_flagged_dark(self):
        self.assertIn("dark_background", self.flags("02_dark_washer_screen.png"))

    def test_cropped_bill_is_flagged_cut_off(self):
        self.assertIn("text_may_be_cut_off_at_side_edge", self.flags("03_blurry_cropped_bill.png"))

    def test_unreadable_label_is_flagged_degraded(self):
        self.assertIn("very_degraded", self.flags("07_unreadable_nutrition.png"))

    def test_dark_screen_enhancement_inverts(self):
        im = Image.open(ROOT / "examples" / "02_dark_washer_screen.png")
        _, steps = enhance(im, analyze(im))
        self.assertTrue(any("inverted" in s for s in steps))

    def test_similarity(self):
        self.assertEqual(similarity("Door Locked", "door   locked"), 1.0)
        self.assertLess(similarity("Calories 230", "Quintan Pata"), 0.5)


if __name__ == "__main__":
    unittest.main()
