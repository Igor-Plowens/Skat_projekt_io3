"""Simple classical-CV single-card detector using reference template matching."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageFilter
from skimage.filters import threshold_otsu
from skimage.measure import label

_DEFAULT_REFERENCES_DIR = Path(__file__).resolve().parents[3] / "data" / "references" / "cards"
_IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".bmp", ".webp"})
_CARD_SIZE = (135, 244)  # Normalized portrait card dimensions (W, H)
_INSET = 5
_BLUR_RADIUS = 2.5
_SHIFTS = (-3, 0, 3)

_RANK_INFO: dict[str, tuple[str, int]] = {
    "A": ("Ass", 11),
    "10": ("10", 10),
    "K": ("Koenig", 4),
    "O": ("Ober", 3),
    "U": ("Unter", 2),
    "9": ("9", 0),
    "8": ("8", 0),
    "7": ("7", 0),
}

_SUIT_NAMES: dict[str, str] = {
    "H": "Herz",
    "S": "Schellen",
    "G": "Gras",
    "E": "Eichel",
}


@dataclass(frozen=True)
class CardInfo:
    """Result returned by `detect_card` for a single-card image."""

    card_id: str | None
    rank: str | None
    rank_name: str | None
    suit: str | None
    suit_name: str | None
    points: int
    confidence: float
    best_guess: str | None = None
    second_best: str | None = None
    second_confidence: float = 0.0
    angle_deg: float = 0.0
    is_backside: bool = False
    is_unknown: bool = False


def _parse_card_id(card_id: str) -> tuple[str, str, int, str, str]:
    rank_code, suit_code = card_id.split("_", 1)
    rank_name, points = _RANK_INFO[rank_code]
    suit_name = _SUIT_NAMES[suit_code]
    return rank_code, rank_name, points, suit_code, suit_name


def _canonical_ref_id(stem: str) -> str | None:
    if stem.strip().lower() == "backside":
        return "backside"
    if "_" not in stem:
        return None
    rank_code, suit_code = (part.strip().upper() for part in stem.split("_", 1))
    if rank_code in _RANK_INFO and suit_code in _SUIT_NAMES:
        return f"{rank_code}_{suit_code}"
    return None


def _load_rgb_image(image: str | Path | Image.Image | np.ndarray) -> Image.Image:
    if isinstance(image, (str, Path)):
        im = Image.open(image)
        if im.format == "JPEG":
            im.draft("RGB", (1020, 768))
        return im.convert("RGB")
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    if isinstance(image, np.ndarray):
        return Image.fromarray(image.astype(np.uint8)).convert("RGB")
    raise TypeError(f"Unsupported image type: {type(image)!r}")


def _largest_component_mask(mask: np.ndarray) -> np.ndarray:
    """Keep only the single largest foreground region (filters out small table glare/specks)."""
    labels = label(mask)
    if labels.max() == 0:
        return mask
    largest_label = int(np.bincount(labels.ravel())[1:].argmax()) + 1
    return labels == largest_label


def _normalize_patch(patch: np.ndarray) -> np.ndarray:
    """Zero-mean per channel and joint L2-normalize (invariant to brightness, preserves color)."""
    arr = patch.astype(np.float32)
    arr = arr - arr.mean(axis=(0, 1), keepdims=True)
    return arr / (float(np.linalg.norm(arr)) + 1e-8)


def _extract_upright_card(
    img: Image.Image, allow_precrop: bool = False
) -> tuple[np.ndarray, float] | None:
    """Isolate the card from the background, deskew its angle, and warp to `_CARD_SIZE`."""
    w0, h0 = img.size
    scale = min(1.0, 1020.0 / max(w0, h0))
    work = img.resize((max(1, int(w0 * scale)), max(1, int(h0 * scale))), Image.Resampling.BILINEAR)

    gray = np.asarray(work.convert("L").filter(ImageFilter.MedianFilter(size=5)), dtype=np.float32)
    if allow_precrop:
        border = np.concatenate([gray[0, :], gray[-1, :], gray[:, 0], gray[:, -1]])
        if float(np.median(border)) > 170.0:
            warped = work.resize(_CARD_SIZE, Image.Resampling.BILINEAR)
            warped = warped.filter(ImageFilter.GaussianBlur(radius=_BLUR_RADIUS))
            return np.asarray(warped, dtype=np.float32), 0.0

    if float(gray.max() - gray.min()) < 1e-6:
        return None
    mask = _largest_component_mask(gray > threshold_otsu(gray))
    ys, xs = np.where(mask)
    if len(xs) < 100:
        return None

    pts = np.stack([xs, ys], axis=1).astype(np.float32)
    if len(pts) > 4000:
        pts = pts[:: len(pts) // 4000]

    def _fit_box(angles_rad: np.ndarray) -> tuple[float, float, float, float, float, float]:
        best: tuple[float, float, float, float, float, float] | None = None
        for theta in angles_rad:
            c, s = float(np.cos(theta)), float(np.sin(theta))
            u = pts[:, 0] * c + pts[:, 1] * s
            v = -pts[:, 0] * s + pts[:, 1] * c
            u0, u1 = float(u.min()), float(u.max())
            v0, v1 = float(v.min()), float(v.max())
            area = (u1 - u0) * (v1 - v0)
            if best is None or area < best[0]:
                best = (area, float(theta), u0, u1, v0, v1)
        assert best is not None
        return best

    _, coarse_theta, *_ = _fit_box(np.deg2rad(np.linspace(0.0, 90.0, 91)))
    _, theta, u0, u1, v0, v1 = _fit_box(coarse_theta + np.deg2rad(np.linspace(-1.5, 1.5, 31)))

    uw, vw = u1 - u0, v1 - v0
    if uw > vw:
        theta += float(np.pi / 2.0)
        c, s = float(np.cos(theta)), float(np.sin(theta))
        u = pts[:, 0] * c + pts[:, 1] * s
        v = -pts[:, 0] * s + pts[:, 1] * c
        u0, u1, v0, v1 = float(u.min()), float(u.max()), float(v.min()), float(v.max())
        uw, vw = u1 - u0, v1 - v0

    c, s = float(np.cos(theta)), float(np.sin(theta))
    sx, sy = uw / _CARD_SIZE[0], vw / _CARD_SIZE[1]
    affine = (c * sx, -s * sy, c * u0 - s * v0, s * sx, c * sy, s * u0 + c * v0)
    warped = work.transform(_CARD_SIZE, Image.Transform.AFFINE, affine, resample=Image.Resampling.BILINEAR)
    warped = warped.filter(ImageFilter.GaussianBlur(radius=_BLUR_RADIUS))
    return np.asarray(warped, dtype=np.float32), float(np.rad2deg(theta) % 180.0)


class CardDetector:
    """Detects which Skat card (or card backside) is shown in an isolated single-card photo."""

    def __init__(
        self,
        references_dir: str | Path | None = None,
        min_confidence: float = 0.65,
        min_backside_confidence: float = 0.35,
        min_margin: float = 0.05,
    ) -> None:
        self.references_dir = Path(references_dir) if references_dir else _DEFAULT_REFERENCES_DIR
        self.min_confidence = min_confidence
        self.min_backside_confidence = min_backside_confidence
        self.min_margin = min_margin
        self._refs: dict[str, np.ndarray] = self._load_references(self.references_dir)

    @staticmethod
    def _load_references(ref_dir: Path) -> dict[str, np.ndarray]:
        refs: dict[str, np.ndarray] = {}
        for path in sorted(ref_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in _IMAGE_EXTENSIONS:
                continue
            card_id = _canonical_ref_id(path.stem)
            if card_id is None:
                continue
            extracted = _extract_upright_card(_load_rgb_image(path), allow_precrop=True)
            if extracted is None:
                continue
            card_arr, _ = extracted
            refs[card_id] = _normalize_patch(card_arr[_INSET:-_INSET, _INSET:-_INSET])
        if not refs:
            raise FileNotFoundError(f"No valid card reference images found in {ref_dir}")
        return refs

    def detect(self, image: str | Path | Image.Image | np.ndarray) -> CardInfo:
        """Identify the card in `image` regardless of its orientation."""
        rgb = _load_rgb_image(image)
        extracted = _extract_upright_card(rgb)
        if extracted is None:
            return CardInfo(
                card_id=None,
                rank=None,
                rank_name=None,
                suit=None,
                suit_name=None,
                points=0,
                confidence=0.0,
                is_unknown=True,
            )

        card_arr, angle_deg = extracted
        h, w = _CARD_SIZE[1], _CARD_SIZE[0]
        scores: dict[str, float] = {}

        for rot_arr in (card_arr, card_arr[::-1, ::-1]):
            for dy in _SHIFTS:
                for dx in _SHIFTS:
                    patch = rot_arr[_INSET + dy : h - _INSET + dy, _INSET + dx : w - _INSET + dx]
                    norm_patch = _normalize_patch(patch)
                    for card_id, ref_norm in self._refs.items():
                        sim = float(np.sum(norm_patch * ref_norm))
                        if sim > scores.get(card_id, -1.0):
                            scores[card_id] = sim

        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        best_id, best_conf = ranked[0]
        second_id, second_conf = ranked[1] if len(ranked) > 1 else (None, 0.0)
        margin = best_conf - second_conf

        required_conf = (
            self.min_backside_confidence if best_id == "backside" else self.min_confidence
        )
        if best_conf < required_conf or margin < self.min_margin:
            return CardInfo(
                card_id=None,
                rank=None,
                rank_name=None,
                suit=None,
                suit_name=None,
                points=0,
                confidence=best_conf,
                best_guess=best_id,
                second_best=second_id,
                second_confidence=second_conf,
                angle_deg=angle_deg,
                is_unknown=True,
            )

        if best_id == "backside":
            return CardInfo(
                card_id="backside",
                rank=None,
                rank_name="Backside",
                suit=None,
                suit_name=None,
                points=0,
                confidence=best_conf,
                best_guess="backside",
                second_best=second_id,
                second_confidence=second_conf,
                angle_deg=angle_deg,
                is_backside=True,
                is_unknown=False,
            )

        rank, rank_name, points, suit, suit_name = _parse_card_id(best_id)
        return CardInfo(
            card_id=best_id,
            rank=rank,
            rank_name=rank_name,
            suit=suit,
            suit_name=suit_name,
            points=points,
            confidence=best_conf,
            best_guess=best_id,
            second_best=second_id,
            second_confidence=second_conf,
            angle_deg=angle_deg,
            is_unknown=False,
        )


@lru_cache(maxsize=4)
def _cached_detector(
    references_dir: str,
    min_confidence: float,
    min_backside_confidence: float,
    min_margin: float,
) -> CardDetector:
    return CardDetector(
        references_dir=references_dir,
        min_confidence=min_confidence,
        min_backside_confidence=min_backside_confidence,
        min_margin=min_margin,
    )


def detect_card(
    image: Any,
    references_dir: str | Path | None = None,
    min_confidence: float = 0.65,
    min_backside_confidence: float = 0.35,
    min_margin: float = 0.05,
) -> CardInfo:
    """Take a single-card image (path, PIL Image, or numpy array) and return `CardInfo`."""
    ref_dir = str(Path(references_dir) if references_dir else _DEFAULT_REFERENCES_DIR)
    detector = _cached_detector(
        ref_dir, min_confidence, min_backside_confidence, min_margin
    )
    return detector.detect(image)
