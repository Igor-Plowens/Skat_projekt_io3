import random
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from skat_analyzer.vision.card_detector import detect_cards, which_player

SAMPLES_DIR = PROJECT_ROOT / "data" / "samples" / "images"
TABLE_DIR = SAMPLES_DIR / "table"  # frames taken from our recorded games (light table)


def cards_by_player(cards):
    """{"left": "A_E", ...} for the players and a list of the skat cards."""
    players = {}
    skat = []
    for card in cards:
        if card["player"] == "skat":
            skat.append(card["card"])
        else:
            players[card["player"]] = card["card"]
    return players, skat


class TestGameFrames(unittest.TestCase):
    def test_full_trick_and_skat(self):
        players, skat = cards_by_player(detect_cards(TABLE_DIR / "full_trick_and_skat.jpg"))
        self.assertEqual(players, {"left": "A_E", "top": "7_E", "right": "8_E"})
        self.assertEqual(skat, ["backside", "backside"])

    def test_three_unters_and_skat(self):
        # from Normalna_gra_diamenty.mp4, 117 s (the frame line of two cards has gaps here)
        players, skat = cards_by_player(detect_cards(TABLE_DIR / "three_unters_and_skat.jpg"))
        self.assertEqual(players, {"left": "U_H", "top": "U_G", "right": "O_S"})
        self.assertEqual(skat, ["backside", "backside"])

    def test_hand_is_not_a_card(self):
        # from Normalna_gra_diamenty.mp4, 116 s: the right card is still under the hand
        players, skat = cards_by_player(detect_cards(TABLE_DIR / "hand_putting_card_down.jpg"))
        self.assertEqual(players, {"left": "U_H", "top": "U_G"})
        self.assertEqual(skat, ["backside", "backside"])

    def test_skat_cards_touching_each_other(self):
        players, skat = cards_by_player(detect_cards(TABLE_DIR / "skat_touching.jpg"))
        self.assertEqual(players, {})
        self.assertEqual(skat, ["backside", "backside"])

    def test_empty_table(self):
        self.assertEqual(detect_cards(TABLE_DIR / "empty_table.jpg"), [])

    def test_points(self):
        cards = detect_cards(TABLE_DIR / "three_unters_and_skat.jpg")
        total = sum(card["points"] for card in cards)
        self.assertEqual(total, 2 + 2 + 3)

    def test_which_player(self):
        self.assertEqual(which_player(0.1, 0.4), "left")
        self.assertEqual(which_player(0.45, 0.1), "top")
        self.assertEqual(which_player(0.85, 0.3), "right")
        self.assertEqual(which_player(0.5, 0.8), "skat")
        self.assertEqual(which_player(0.9, 0.8), "right")  # bottom corner, not the skat


class TestSingleCardPhotos(unittest.TestCase):
    """The single-card photos (dark table) from data/samples/images."""

    def test_all_sample_photos(self):
        found = []
        for path in sorted(SAMPLES_DIR.glob("*.jpg")):
            cards = detect_cards(path)
            self.assertEqual(len(cards), 1, path.name)
            found.append(cards[0]["card"])
        self.assertIn("backside", found)
        self.assertEqual(len(set(found)), 33)  # all 32 cards + the backside, no duplicates

    def test_rotated_card(self):
        photo = Image.open(SAMPLES_DIR / "IMG_20261201_111914323.jpg").convert("RGB")  # 10_H
        photo = photo.resize((1000, 750))
        rng = random.Random(1)
        for _ in range(4):
            rotated = photo.rotate(rng.uniform(0, 360), fillcolor=(38, 39, 46))
            cards = detect_cards(np.array(rotated))
            self.assertEqual(cards[0]["card"], "10_H")


if __name__ == "__main__":
    unittest.main()
