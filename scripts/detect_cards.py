"""Prints the cards found in an image, or in every image of a folder.

Usage:
    python scripts/detect_cards.py                      (all images in data/samples/images)
    python scripts/detect_cards.py path/to/image.jpg
    python scripts/detect_cards.py path/to/folder
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from skat_analyzer.vision import detect_cards

if len(sys.argv) > 1:
    target = Path(sys.argv[1])
else:
    target = PROJECT_ROOT / "data" / "samples" / "images"

if target.is_dir():
    paths = sorted(list(target.glob("*.jpg")) + list(target.glob("*.png")))
else:
    paths = [target]

for path in paths:
    cards = detect_cards(path)
    print(path.name + ":", len(cards), "card(s)")
    for card in cards:
        print("   ", card["player"], "->", card["name"], "(" + str(card["points"]) + " pts, score " + str(card["score"]) + ")")
