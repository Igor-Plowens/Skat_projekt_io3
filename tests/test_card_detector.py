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
TABLE_COLOR = (38, 39, 46)

# A few sample photos and the card that is on them.
ACORN_ACE = "IMG_20261201_111716854.jpg"  # A_E
HEART_TEN = "IMG_20261201_111914323.jpg"  # 10_H
GRASS_NINE = "IMG_20261201_111845537.jpg"  # 9_G


def cut_card_from_sample(filename, size):
    """Cuts the card (with a bit of table around it) out of a sample photo."""
    photo = Image.open(SAMPLES_DIR / filename).convert("RGB")
    photo = photo.resize((1000, 750))
    bright = np.array(photo.convert("L")) > 128
    rows = np.where(bright.sum(axis=1) > 10)[0]  # rows/columns with more than a few bright pixels
    cols = np.where(bright.sum(axis=0) > 10)[0]
    card = photo.crop((cols[0] - 10, rows[0] - 10, cols[-1] + 10, rows[-1] + 10))
    scale = size / max(card.size)
    return card.resize((round(card.width * scale), round(card.height * scale)))


def make_table(cards, width=1600, height=1200, card_size=260):
    """Makes a fake table photo. `cards` is a list of (sample filename, x, y, angle),
    x and y are fractions of the image size."""
    table = Image.new("RGB", (width, height), TABLE_COLOR)
    for filename, x, y, angle in cards:
        card = cut_card_from_sample(filename, card_size)
        card = card.rotate(angle, expand=True, fillcolor=TABLE_COLOR)
        table.paste(card, (round(x * width - card.width / 2), round(y * height - card.height / 2)))
    return table


class TestSingleCards(unittest.TestCase):
    def test_all_sample_photos(self):
        found = []
        for path in sorted(SAMPLES_DIR.glob("*.jpg")):
            cards = detect_cards(path)
            self.assertEqual(len(cards), 1, path.name)
            found.append(cards[0]["card"])
        self.assertIn("backside", found)
        self.assertNotIn(None, found)
        self.assertEqual(len(set(found)), 33)  # all 32 cards + the backside, no duplicates

    def test_rotated_card(self):
        photo = Image.open(SAMPLES_DIR / HEART_TEN).convert("RGB").resize((1000, 750))
        for angle in [30, 90, 145, 200, 300]:
            rotated = photo.rotate(angle, fillcolor=TABLE_COLOR)
            cards = detect_cards(np.array(rotated))
            self.assertEqual(cards[0]["card"], "10_H")
            self.assertEqual(cards[0]["points"], 10)


class TestTable(unittest.TestCase):
    def test_three_cards(self):
        table = make_table([
            (ACORN_ACE, 0.2, 0.5, 37),
            (HEART_TEN, 0.8, 0.45, 100),
            (GRASS_NINE, 0.5, 0.8, -12),
        ])
        cards = detect_cards(table)
        players = {card["player"]: card["card"] for card in cards}
        self.assertEqual(players, {"left": "A_E", "right": "10_H", "bottom": "9_G"})

    def test_three_small_cards_in_hd_frame(self):
        table = make_table([
            (ACORN_ACE, 0.25, 0.4, 200),
            (HEART_TEN, 0.75, 0.55, 15),
            (GRASS_NINE, 0.45, 0.8, 80),
        ], width=1920, height=1080, card_size=150)
        cards = detect_cards(table)
        players = {card["player"]: card["card"] for card in cards}
        self.assertEqual(players, {"left": "A_E", "right": "10_H", "bottom": "9_G"})

    def test_random_tables(self):
        rng = random.Random(1)
        samples = sorted(SAMPLES_DIR.glob("*.jpg"))
        spots = {"left": (0.2, 0.5), "right": (0.8, 0.5), "bottom": (0.5, 0.8)}
        for _ in range(5):
            chosen = rng.sample(samples, 3)
            expected = {}
            cards = []
            for player, path in zip(rng.sample(list(spots), rng.randint(0, 3)), chosen):
                x, y = spots[player]
                cards.append((path.name, x, y, rng.uniform(0, 360)))
                expected[player] = detect_cards(path)[0]["card"]
            found = detect_cards(make_table(cards))
            self.assertEqual({card["player"]: card["card"] for card in found}, expected)

    def test_empty_table(self):
        self.assertEqual(detect_cards(make_table([])), [])

    def test_which_player(self):
        self.assertEqual(which_player(0.1, 0.5), "left")
        self.assertEqual(which_player(0.9, 0.4), "right")
        self.assertEqual(which_player(0.5, 0.9), "bottom")
        self.assertEqual(which_player(0.3, 0.6), "left")


if __name__ == "__main__":
    unittest.main()
