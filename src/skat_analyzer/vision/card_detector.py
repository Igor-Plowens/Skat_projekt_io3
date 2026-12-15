"""Finds Skat cards in a photo taken from above, recognizes them and says which player
each card belongs to.

How it works:
1. The image is turned grey and split into "bright" (cards) and "dark" (table) pixels
   with Otsu thresholding.
2. Every bright blob that is big enough and shaped like a card is treated as a card.
3. Each card is cut out, rotated so it stands upright and resized to a fixed size.
4. The card is compared with every reference image (data/references/cards) and the most
   similar one wins.
5. The player is decided by where the card lies compared to the middle of the image:
   below the middle -> "bottom", otherwise "left" or "right".
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops

REFERENCES_DIR = Path(__file__).resolve().parents[3] / "data" / "references" / "cards"

WORK_WIDTH = 1600  # every image is resized to this width before processing
CARD_WIDTH = 40  # every card is resized to this size before comparing
CARD_HEIGHT = 72
BORDER = 2  # pixels cut off each side of a card, the edges are noisy
MIN_SCORE = 0.1  # if the best match is worse than this, the card is "unknown"

POINTS = {"A": 11, "10": 10, "K": 4, "O": 3, "U": 2, "9": 0, "8": 0, "7": 0}
RANK_NAMES = {"A": "Ass", "10": "10", "K": "Koenig", "O": "Ober", "U": "Unter", "9": "9", "8": "8", "7": "7"}
SUIT_NAMES = {"E": "Eichel", "G": "Gras", "H": "Herz", "S": "Schellen"}

# Reference cards, filled the first time they are needed: {"A_E": image, ...}
references = {}


def load_image(image):
    """Accepts a file path, a PIL image or a numpy RGB array. Returns a numpy RGB array
    resized to WORK_WIDTH. (OpenCV frames are BGR: pass frame[:, :, ::-1] instead.)"""
    if isinstance(image, (str, Path)):
        image = Image.open(image)
    elif isinstance(image, np.ndarray):
        image = Image.fromarray(image)
    image = image.convert("RGB")
    height = round(image.height * WORK_WIDTH / image.width)
    image = image.resize((WORK_WIDTH, height))
    return np.array(image)


def find_card_regions(image):
    """Returns the regions (skimage regionprops) of the image that look like cards."""
    gray = image.mean(axis=2)
    mask = gray > threshold_otsu(gray)
    mask = ndimage.binary_closing(mask, iterations=2)  # close small gaps in the card edge
    mask = ndimage.binary_fill_holes(mask)  # the dark pictures on a card are holes in the mask
    table_brightness = np.median(gray)

    regions = []
    for region in regionprops(label(mask), intensity_image=gray):
        if region.area < 0.001 * gray.size:
            continue  # too small, just noise
        if region.intensity_mean < table_brightness + 40:
            continue  # not much brighter than the table
        ratio = region.axis_major_length / region.axis_minor_length
        if ratio < 1.3 or ratio > 2.3:
            continue  # not a card shape
        if region.solidity < 0.9:
            continue  # strange shape, e.g. two cards touching each other
        regions.append(region)
    return regions


def cut_out_card(image, region):
    """Cuts one card out of the image, rotates it upright and resizes it."""
    top, left, bottom, right = region.bbox
    card = image[top:bottom, left:right].copy()
    card[~region.image] = 0  # make everything around the card black

    card = Image.fromarray(card)
    card = card.rotate(-math.degrees(region.orientation), expand=True, resample=Image.BILINEAR)
    card = card.crop(card.getbbox())  # cut away the black around the card
    card = card.resize((CARD_WIDTH, CARD_HEIGHT))

    card = np.array(card, dtype=float)
    return card[BORDER:-BORDER, BORDER:-BORDER]


def load_references():
    """Loads all reference cards once and remembers them in `references`."""
    if len(references) > 0:
        return references
    paths = list(REFERENCES_DIR.glob("*/*.jpg")) + list(REFERENCES_DIR.glob("*/*.png"))
    for path in paths:
        image = load_image(path)
        regions = find_card_regions(image)
        biggest = max(regions, key=lambda region: region.area)
        references[path.stem] = cut_out_card(image, biggest)  # path.stem is e.g. "A_E"
    return references


def similarity(card1, card2):
    """Correlation of the two images, averaged over the red, green and blue channel.
    1 = identical, 0 = nothing in common."""
    total = 0
    for channel in range(3):
        a = card1[:, :, channel].ravel()
        b = card2[:, :, channel].ravel()
        total += np.corrcoef(a, b)[0, 1]
    return total / 3


def recognize(card):
    """Returns the name of the most similar reference card and its score."""
    best_name = None
    best_score = -1
    for name, reference in load_references().items():
        upside_down = np.rot90(reference, 2)  # the card can lie either way round
        score = max(similarity(card, reference), similarity(card, upside_down))
        if score > best_score:
            best_name = name
            best_score = score
    return best_name, best_score


def which_player(x, y):
    """x, y = card centre as a fraction of the image size (0 to 1)."""
    dx = x - 0.5
    dy = y - 0.5
    if dy > abs(dx):
        return "bottom"
    if dx < 0:
        return "left"
    return "right"


def detect_cards(image):
    """Finds all cards in the image.

    Returns a list with one dictionary per card, for example:
        {"card": "A_E", "name": "Ass Eichel", "points": 11, "player": "left",
         "score": 0.93, "x": 0.21, "y": 0.48}
    "card" is "backside" for a card lying face down and None if it was not recognized.
    "x" and "y" are the card centre as a fraction of the image width and height.
    """
    image = load_image(image)
    height, width = image.shape[0], image.shape[1]

    cards = []
    for region in find_card_regions(image):
        name, score = recognize(cut_out_card(image, region))
        y, x = region.centroid
        x = float(x / width)
        y = float(y / height)

        if score < MIN_SCORE:
            card = {"card": None, "name": "unknown", "points": 0}
        elif name == "backside":
            card = {"card": "backside", "name": "backside", "points": 0}
        else:
            rank, suit = name.split("_")
            card = {"card": name, "name": RANK_NAMES[rank] + " " + SUIT_NAMES[suit], "points": POINTS[rank]}

        card["player"] = which_player(x, y)
        card["score"] = round(float(score), 3)
        card["x"] = round(x, 3)
        card["y"] = round(y, 3)
        cards.append(card)
    return cards
