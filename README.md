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
