"""Plays a video and shows on top of it which cards the program detects.

Every card gets a label at its position on the table, and the list of all detected
cards is shown in the top left corner.

Detecting the cards in one frame takes about 0.2 seconds, so the cards are only
detected every DETECT_EVERY_SECONDS and the last result is shown in between. Because of
that the video plays a bit slower than normal.

Keys: space = pause / continue, q or Esc = quit.

Needs OpenCV with window support:  pip install opencv-python
Run:                               python scripts/play_video.py
"""

import os
import sys
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "xcb")  # OpenCV's window has no Wayland support, use X11
import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from skat_analyzer.vision import detect_cards
from skat_analyzer.vision.card_detector import load_references

# ---- settings ----
VIDEO = PROJECT_ROOT / "data" / "samples" / "videos" / "Normalna_gra_dzwonki.mp4"
DETECT_EVERY_SECONDS = 0.5
WINDOW_WIDTH = 1280  # the video is shown smaller, 1920 px does not fit on most screens

PLAYER_COLOURS = {  # OpenCV uses BGR colours
    "left": (255, 150, 50),
    "top": (50, 200, 50),
    "right": (50, 150, 255),
    "skat": (200, 200, 200),
}


def find_picture_area(frame):
    """Returns (left, top, width, height) of the part of the frame without the black bars.
    detect_cards() cuts the bars off the same way, and its x, y are fractions of this area."""
    columns = np.where(frame.mean(axis=(0, 2)) > 10)[0]
    rows = np.where(frame.mean(axis=(1, 2)) > 10)[0]
    if len(columns) == 0 or len(rows) == 0:
        return 0, 0, frame.shape[1], frame.shape[0]
    return columns[0], rows[0], columns[-1] - columns[0] + 1, rows[-1] - rows[0] + 1


def card_text(card):
    if card["card"] is None:
        return card["player"] + ": unknown"
    if card["card"] == "backside":
        return card["player"] + ": backside"
    return card["player"] + ": " + card["name"] + " (" + str(card["points"]) + ") " + str(card["score"])


def draw_text(frame, text, x, y, colour):
    """Writes text with a black box behind it, so it can be read on the white table."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (width, height), _ = cv2.getTextSize(text, font, 0.9, 2)
    cv2.rectangle(frame, (x - 5, y - height - 8), (x + width + 5, y + 8), (0, 0, 0), -1)
    cv2.putText(frame, text, (x, y), font, 0.9, colour, 2)


def draw_overlay(frame, cards, seconds, picture_area):
    left, top, width, height = picture_area

    # a label on every card
    for card in cards:
        x = int(left + card["x"] * width)
        y = int(top + card["y"] * height)
        colour = PLAYER_COLOURS[card["player"]]
        cv2.circle(frame, (x, y), 10, colour, -1)
        draw_text(frame, card_text(card), x - 100, y - 20, colour)

    # the list of all cards in the top left corner
    lines = ["time " + str(round(seconds, 1)) + " s, " + str(len(cards)) + " card(s)"]
    for card in cards:
        lines.append(card_text(card))
    for i, line in enumerate(lines):
        draw_text(frame, line, 20, 40 + i * 40, (255, 255, 255))


# Load the reference cards before playing (takes a few seconds). Otherwise it would happen
# when the first card is recognized, and the video would stop there for a while.
print("Loading reference cards...")
load_references()

video = cv2.VideoCapture(str(VIDEO))
if not video.isOpened():
    print("Could not open", VIDEO)
    sys.exit(1)
fps = video.get(cv2.CAP_PROP_FPS)
detect_every_frames = max(1, round(fps * DETECT_EVERY_SECONDS))

cards = []
picture_area = (0, 0, 1, 1)
frame_number = 0
paused = False
while True:
    frame_started = time.time()
    if not paused:
        ok, frame = video.read()
        if not ok:
            break  # end of the video
        if frame_number % detect_every_frames == 0:
            cards = detect_cards(frame[:, :, ::-1])  # OpenCV gives BGR, detect_cards wants RGB
            picture_area = find_picture_area(frame)
        shown = frame.copy()
        draw_overlay(shown, cards, frame_number / fps, picture_area)
        window_height = round(shown.shape[0] * WINDOW_WIDTH / shown.shape[1])
        cv2.imshow("Skat - detected cards", cv2.resize(shown, (WINDOW_WIDTH, window_height)))
        frame_number += 1

    # wait until it's time for the next frame (the work above already took some of that time)
    work_ms = (time.time() - frame_started) * 1000
    key = cv2.waitKey(max(1, round(1000 / fps - work_ms))) & 0xFF
    if key == ord("q") or key == 27:  # 27 = Esc
        break
    if key == ord(" "):
        paused = not paused
    if cv2.getWindowProperty("Skat - detected cards", cv2.WND_PROP_VISIBLE) < 1:
        break  # the window was closed with its X button

video.release()
cv2.destroyAllWindows()
