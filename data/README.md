# Data Directory

This directory stores all reference templates, sample media, and evaluation datasets used across the project.

## Directory Layout

- `references/` — Reference templates for classical computer vision card matching:
  - `cards/` — Full normalized card templates (32 cards of the German/Saxon pattern deck).
    Naming convention: `<suit>_<rank>.png` (lowercase):
    - Suits: `eichel`, `gras`, `herz`, `schellen`
    - Ranks: `7`, `8`, `9`, `10`, `unter`, `ober`, `koenig`, `ass`
    - Examples: `eichel_ass.png`, `gras_10.png`, `herz_unter.png`, `schellen_7.png`
  - `suits/` — Isolated suit symbol masks/templates for contour & template matching:
    - `eichel.png`, `gras.png`, `herz.png`, `schellen.png`
  - `ranks/` — Corner index templates for blotki (`7.png`, `8.png`, `9.png`, `10.png`).
  - `figures/` — Symbol layout masks/templates for figury (`ass.png`, `koenig.png`, `ober.png`, `unter.png`).
- `samples/` — Local development inputs:
  - `images/` — Single-card photographs and overhead table snapshots.
  - `videos/` — Full or partial Skat deal recordings (large video files are gitignored).
  - `audio/` — Audio recordings or text transcripts of bidding & declarations.
- `evaluation/` — Ground-truth labels (e.g., JSON/CSV manifests) for benchmarking card accuracy, bidding parsing, and rule violation detection.
