"""Prints the cards found in an image, in every image of a folder, or in a video
(one frame per second).

Usage:
    python scripts/detect_cards.py                      (all images in data/samples/images)
    python scripts/detect_cards.py path/to/image.jpg
    python scripts/detect_cards.py path/to/folder
    python scripts/detect_cards.py path/to/video.mp4    (needs OpenCV: pip install opencv-python)
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from skat_analyzer.vision import detect_cards


def print_cards(title, cards):
    print(title + ":", len(cards), "card(s)")
    for card in cards:
        print("   ", card["player"], "->", card["name"], "(" + str(card["points"]) + " pts, score " + str(card["score"]) + ")")


if len(sys.argv) > 1:
    target = Path(sys.argv[1])
else:
    target = PROJECT_ROOT / "data" / "samples" / "images"

if target.suffix.lower() in [".mp4", ".avi", ".mov", ".mkv"]:
    import cv2

    video = cv2.VideoCapture(str(target))
    fps = video.get(cv2.CAP_PROP_FPS)
    frame_number = 0
    while True:
        ok, frame = video.read()
        if not ok:
            break
        if frame_number % round(fps) == 0:  # one frame per second
            rgb = frame[:, :, ::-1]  # OpenCV gives BGR, we need RGB
            print_cards("second " + str(frame_number // round(fps)), detect_cards(rgb))
        frame_number += 1
elif target.is_dir():
    for path in sorted(list(target.glob("*.jpg")) + list(target.glob("*.png"))):
        print_cards(path.name, detect_cards(path))
else:
    print_cards(target.name, detect_cards(target))
