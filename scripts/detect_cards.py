#!/usr/bin/env python3
"""Run single-card detection on an image file or directory of images."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _PROJECT_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from skat_analyzer.vision import detect_card


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect Skat card(s) from image(s).")
    parser.add_argument(
        "target",
        nargs="?",
        type=Path,
        default=_PROJECT_ROOT / "data" / "samples" / "images",
        help="Path to an image file or directory (default: data/samples/images).",
    )
    args = parser.parse_args()

    paths = (
        sorted(p for p in args.target.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
        if args.target.is_dir()
        else [args.target]
    )

    for path in paths:
        info = detect_card(path)
        if info.is_unknown:
            print(
                f"{path.name}: UNKNOWN "
                f"(closest={info.best_guess} {info.confidence:.3f}, "
                f"2nd={info.second_best} {info.second_confidence:.3f})"
            )
        elif info.is_backside:
            print(
                f"{path.name}: backside "
                f"(conf={info.confidence:.3f}, angle={info.angle_deg:.1f}°)"
            )
        else:
            print(
                f"{path.name}: {info.card_id} ({info.rank_name} {info.suit_name}, "
                f"{info.points} pts, conf={info.confidence:.3f}, angle={info.angle_deg:.1f}°)"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
