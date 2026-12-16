# Skat_projekt_io3

Team project for analyzing 3-player **Skat** games from video and audio (ISPA/DSkV rules, 32-card German/Saxon deck) using **classical image processing** (no neural networks / deep learning), external speech-to-text for bidding/declarations, and a rule/scoring engine.

Reference specifications: [`info/skat.pdf`](info/skat.pdf) and [`info/Skat.pptx`](info/Skat.pptx).

## Directory Structure

```text
projekt_skat/
├── info/                        # Project specification & presentation slides
├── data/                        # Reference templates, test media, and evaluation labels
│   ├── references/
│   │   ├── cards/               # Full normalized reference card images (32 cards)
│   │   ├── suits/               # Suit symbol templates (eichel, gras, herz, schellen)
│   │   ├── ranks/               # Corner index templates for blotki (7, 8, 9, 10)
│   │   └── figures/             # Layout masks/templates for figury (unter, ober, koenig, ass)
│   ├── samples/
│   │   ├── images/              # Single-card & overhead table photos for testing
│   │   ├── videos/              # Recorded Skat deals (large videos are gitignored)
│   │   └── audio/               # Bidding & declaration audio clips / transcripts
│   └── evaluation/              # Ground-truth labels & accuracy benchmark manifests
├── src/
│   └── skat_analyzer/
│       ├── core/                # Shared domain types & inter-module contracts
│       ├── vision/              # Visual module (card recognition & table tracking)
│       ├── audio/               # Audio module (STT integration & bidding parser)
│       ├── game_engine/         # Game state machine, rule checking, and scoring
│       └── pipeline/            # End-to-end orchestration tying modules together
├── scripts/                     # CLI / quick-test entry-point scripts
└── tests/                       # Unit and integration tests
```

## What Each Directory Is For

- **`info/`** — Reference documents describing the rules, constraints, and planned design (`skat.pdf`, `Skat.pptx`).
- **`data/`** — All non-code data assets (see [`data/README.md`](data/README.md) for file naming conventions):
  - `references/` holds the ground-truth templates needed by classical CV (`cards/`, `suits/`, `ranks/` for *blotki* 7–10, and `figures/` for *figury* Unter–Ass).
  - `samples/` holds raw test inputs (`images/` for single-card work, `videos/` and `audio/` for full-deal testing).
  - `evaluation/` holds labeled test sets for measuring card recognition, bidding, and rule-detection accuracy.
- **`src/skat_analyzer/`** — Main Python package split by team responsibility:
  - **`core/`** — Shared data structures used across all modules (card suit/rank/point definitions, detection results, bidding/declaration events, rule violations, and deal reports).
  - **`vision/`** — Computer vision module. Starts with **single-image card recognition** (segmentation, perspective warp, corner/center ROI extraction, suit shape matching, blotka/figura rank recognition, `UNKNOWN` fallback on occlusion) and later expands to **video table tracking** (2-card skat check, player attribution by position/orientation, trick closing).
  - **`audio/`** — Wraps an external speech-to-text engine and normalizes spoken Polish/German bidding and game declarations (`pas`, `tak`, valid bid values, `Grand`, `Null`, suits, `Hand`, `Schneider`, `Schwarz`, `Ouvert`).
  - **`game_engine/`** — Deterministic deal state machine enforcing Skat rules (`Farbe bedienen`, Jacks as trumps, lead/turn order, duplicate card checks, 120-point consistency check) and computing final scores (ISPA/DSkV & Seeger-Fabian).
  - **`pipeline/`** — Connects `vision`, `audio`, and `game_engine` into single-card and full-video analysis workflows.
- **`scripts/`** — Standalone runnable scripts (e.g., testing card detection on a single photo).
- **`tests/`** — Automated tests for each module and end-to-end scenarios.

## Vision module: how to use it

Everything is in [`src/skat_analyzer/vision/card_detector.py`](src/skat_analyzer/vision/card_detector.py) (the explanation of the algorithm is at the top of that file).

```python
from skat_analyzer.vision import detect_cards

cards = detect_cards("photo.jpg")   # also accepts a PIL image or a numpy RGB array
# [{"card": "A_E", "name": "Ass Eichel", "points": 11, "player": "left",
#   "score": 0.93, "x": 0.21, "y": 0.48}, ...]
```

- One dictionary per card found: during a trick there are up to 3 played cards, plus the 2 skat cards if the skat was not taken.
- Camera setup (like in our recordings): the camera stands behind the skat, so the skat lies at the bottom in the middle of the image and the players sit on the left, at the top and on the right.
- `"player"` is `"left"`, `"top"`, `"right"` or `"skat"`, decided by where the card lies in the image.
- `"card"` is `"backside"` for a face-down card (recognized by its yellow colour). Things that don't look like any card well enough (score below 0.45: a hand, a card that is blurred or mostly covered) are left out of the list instead of being guessed.
- `"x"`, `"y"` are the card centre as a fraction of the image width/height (black bars at the sides of the video are cut off first).
- OpenCV frames are BGR, pass `frame[:, :, ::-1]` to convert them to RGB.
- Works on a light table (our recordings) and on a dark table (the reference photos).
- Not handled: cards that overlap each other (except the two skat cards touching) and the open hand of an Ouvert game (the cards lie close together; many of them are found, but some are misread).
- Frames where someone is just putting a card down can miss the card or (rarely) give a wrong one. Only trust a card when it is the same in several frames in a row.

Running (from any folder):

```bash
python scripts/detect_cards.py                  # all images in data/samples/images
python scripts/detect_cards.py photo.jpg        # one image or a folder
python scripts/detect_cards.py game.mp4         # a video, one frame per second (needs: pip install opencv-python)
python scripts/play_video.py                    # plays a video with the detected cards drawn on it (set VIDEO at the top)
python tests/test_card_detector.py              # tests (use frames in data/samples/images/table)
```
