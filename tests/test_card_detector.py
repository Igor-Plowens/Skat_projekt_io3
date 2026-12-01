import random
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from skat_analyzer.vision import CardInfo, detect_card

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_REF_DIR = _PROJECT_ROOT / "data" / "references" / "cards"
_SAMPLES_DIR = _PROJECT_ROOT / "data" / "samples" / "images"


class TestCardDetector(unittest.TestCase):
    def test_detects_randomly_rotated_reference_cards(self) -> None:
        rng = random.Random(42)
        test_cases = [
            (_REF_DIR / "A" / "A_E.png", "A_E", "Ass", "Eichel", 11),
            (_REF_DIR / "K" / "K_H.png", "K_H", "Koenig", "Herz", 4),
            (_REF_DIR / "O" / "O_S.png", "O_S", "Ober", "Schellen", 3),
            (_REF_DIR / "U" / "U_G.png", "U_G", "Unter", "Gras", 2),
            (_REF_DIR / "blotki" / "10_H.png", "10_H", "10", "Herz", 10),
        ]
        for ref_path, expected_id, expected_rank, expected_suit, expected_pts in test_cases:
            angle = rng.uniform(0, 360)
            card_img = Image.open(ref_path).convert("RGB").resize((220, 398))
            rotated = card_img.rotate(angle, expand=True, fillcolor=(45, 45, 48))

            canvas = Image.new("RGB", (800, 600), color=(45, 45, 48))
            ox = (800 - rotated.width) // 2
            oy = (600 - rotated.height) // 2
            canvas.paste(rotated, (ox, oy))

            # Test PIL Image and numpy ndarray inputs
            for inp in (canvas, np.asarray(canvas)):
                info = detect_card(inp)
                self.assertIsInstance(info, CardInfo)
                self.assertFalse(info.is_unknown)
                self.assertEqual(info.card_id, expected_id)
                self.assertEqual(info.rank_name, expected_rank)
                self.assertEqual(info.suit_name, expected_suit)
                self.assertEqual(info.points, expected_pts)

    def test_detects_real_sample_photos_and_rejects_card_back(self) -> None:
        expected_samples = {
            "IMG_20261201_111716854.jpg": "A_E",
            "IMG_20261201_111726536.jpg": "K_E",
            "IMG_20261201_111733118.jpg": "O_E",
            "IMG_20261201_111819158.jpg": "U_E",
            "IMG_20261201_111914323.jpg": "10_H",
        }
        for filename, expected_id in expected_samples.items():
            info = detect_card(_SAMPLES_DIR / filename)
            self.assertFalse(info.is_unknown, msg=f"Unexpectedly unknown: {filename} ({info})")
            self.assertEqual(info.card_id, expected_id)

        card_back = detect_card(_SAMPLES_DIR / "IMG_20261201_112107566.jpg")
        self.assertTrue(card_back.is_unknown)
        self.assertIsNone(card_back.card_id)


if __name__ == "__main__":
    unittest.main()
