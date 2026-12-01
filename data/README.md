# Data Directory

This directory stores all reference templates, sample media, and evaluation datasets used across the project.

## Directory Layout

- `references/` — Reference templates for classical computer vision card matching:
  - `cards/` — Reference photos for all 32 cards of the German/Saxon pattern deck plus the card backside, grouped by rank/type directory (`A/`, `K/`, `O/`, `U/`, `10/`, `9/`, `8/`, `7/`, `backside/`).
    Naming convention: `<RANK>_<SUIT>.<ext>` (case-insensitive, e.g. `.jpg` or `.png`):
    - Ranks: `A`, `K`, `O`, `U`, `10`, `9`, `8`, `7`
    - Suits: `H` (Herz), `S` (Schellen), `G` (Gras), `E` (Eichel)
    - Card back: `backside/backside.jpg`
    - Examples: `A/A_E.jpg`, `10/10_h.jpg`, `7/7_S.jpg`, `backside/backside.jpg`
  - `suits/` — Optional isolated suit symbol masks/templates.
  - `ranks/` — Optional corner index templates for blotki.
  - `figures/` — Optional symbol layout masks/templates for figury.
- `samples/` — Local development inputs:
  - `images/` — Single-card photographs and overhead table snapshots.
  - `videos/` — Full or partial Skat deal recordings (large video files are gitignored).
  - `audio/` — Audio recordings or text transcripts of bidding & declarations.
- `evaluation/` — Ground-truth labels (e.g., JSON/CSV manifests) for benchmarking card accuracy, bidding parsing, and rule violation detection.
