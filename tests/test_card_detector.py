import random
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from skat_analyzer.vision import CardInfo, detect_card

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SAMPLES_DIR = _PROJECT_ROOT / "data" / "samples" / "images"


class TestCardDetector(unittest.TestCase):
    def test_detects_randomly_rotated_card_inputs(self) -> None:
        rng = random.Random(42)
        sample_cases = [
            ("IMG_20261201_111716854.jpg", "A_E", "Ass", "Eichel", 11),
            ("IMG_20261201_111914323.jpg", "10_H", "10", "Herz", 10),
            ("IMG_20261201_111845537.jpg", "9_G", "9", "Gras", 0),
        ]
        for filename, expected_id, expected_rank, expected_suit, expected_pts in sample_cases:
            angle = rng.uniform(0, 360)
            src = Image.open(_SAMPLES_DIR / filename).convert("RGB")
            src.thumbnail((1020, 768))
            rotated = src.rotate(angle, expand=False, fillcolor=(45, 50, 62))

            for inp in (rotated, np.asarray(rotated)):
                info = detect_card(inp)
                self.assertIsInstance(info, CardInfo)
                self.assertFalse(info.is_unknown)
                self.assertFalse(info.is_backside)
                self.assertEqual(info.card_id, expected_id)
                self.assertEqual(info.rank_name, expected_rank)
                self.assertEqual(info.suit_name, expected_suit)
                self.assertEqual(info.points, expected_pts)

    def test_detects_all_32_cards_and_backside_in_samples(self) -> None:
        detected_cards: set[str] = set()
        backside_count = 0

        for path in sorted(_SAMPLES_DIR.glob("*.jpg")):
            info = detect_card(path)
            self.assertFalse(info.is_unknown, msg=f"Unexpectedly unknown: {path.name} ({info})")
            assert info.card_id is not None
            if info.is_backside:
                backside_count += 1
                self.assertEqual(info.card_id, "backside")
                self.assertEqual(info.points, 0)
            else:
                detected_cards.add(info.card_id)

        self.assertEqual(len(detected_cards), 32)
        self.assertEqual(backside_count, 1)


if __name__ == "__main__":
    unittest.main()
