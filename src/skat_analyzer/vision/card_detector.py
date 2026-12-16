"""Finds Skat cards in a photo/video frame taken from above, recognizes them and says
which player each card belongs to.

Camera setup: the camera stands behind the skat, so the skat lies at the bottom in the
middle of the image and the three players sit on the left, at the top and on the right.

How it works:
1. Black bars at the sides of the image (from the video) are cut off.
2. The table brightness is estimated at every point (it is not even because of the lamp).
   Pixels that differ from the table (darker, much brighter or colourful) are marked.
   The printed frame line around every card closes the card, so after filling the holes
   every card becomes one white blob. (If the frame line has gaps, the convex hull is used.)
3. Every blob that is big enough and shaped like a card is treated as a card.
4. Each card is cut out (a rectangle around the blob centre), rotated so it stands upright
   and resized to a fixed size.
5. The card is compared with every reference image (data/references/cards) and the most
   similar one wins. If nothing is similar enough, the blob is not a card (e.g. a hand).
6. The player is decided by where the card lies in the image: bottom middle -> "skat",
   otherwise "left", "top" or "right" of the middle.
"""

import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.measure import label, regionprops

REFERENCES_DIR = Path(__file__).resolve().parents[3] / "data" / "references" / "cards"

WORK_WIDTH = 1000  # every image is resized to this width before processing
CARD_WIDTH = 40  # every card is resized to this size before comparing
CARD_HEIGHT = 72
EROSION = 8  # how many pixels find_card_regions takes off every blob
BORDER = 2  # pixels cut off each side of a card, the edges are noisy
MIN_SCORE = 0.45  # if the best match is worse than this, it is not a card we can recognize

POINTS = {"A": 11, "10": 10, "K": 4, "O": 3, "U": 2, "9": 0, "8": 0, "7": 0}
RANK_NAMES = {"A": "Ass", "10": "10", "K": "Koenig", "O": "Ober", "U": "Unter", "9": "9", "8": "8", "7": "7"}
SUIT_NAMES = {"E": "Eichel", "G": "Gras", "H": "Herz", "S": "Schellen"}

# Reference cards, filled the first time they are needed: {"A_E": image, ...}
# There are two versions, one for cards on a dark table and one for a light table.
references_dark_table = {}
references_light_table = {}


def load_image(image):
    """Accepts a file path, a PIL image or a numpy RGB array. Returns a numpy RGB array
    resized to WORK_WIDTH. (OpenCV frames are BGR: pass frame[:, :, ::-1] instead.)"""
    if isinstance(image, (str, Path)):
        image = Image.open(image)
        image.draft("RGB", (WORK_WIDTH, WORK_WIDTH))  # big JPEGs: decode them smaller, much faster
    elif isinstance(image, np.ndarray):
        image = Image.fromarray(image)
    image = np.array(image.convert("RGB"))

    # cut off the black bars at the sides of the video (and at the top/bottom, if any)
    columns = np.where(image.mean(axis=(0, 2)) > 10)[0]
    rows = np.where(image.mean(axis=(1, 2)) > 10)[0]
    if len(columns) > 0 and len(rows) > 0:  # (a completely black image has nothing to cut)
        image = image[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]

    image = Image.fromarray(image)
    height = round(image.height * WORK_WIDTH / image.width)
    image = image.resize((WORK_WIDTH, height))
    return np.array(image)


def table_value(values):
    """Estimates what the table looks like at every point of the image (it is not even
    because of the lamp): the median of a big neighbourhood, so the cards don't count.
    It is computed on a 20x smaller copy because the median filter is slow
    (31 pixels there = about 600 pixels in the image)."""
    small = values[::20, ::20]
    small = ndimage.median_filter(small, size=31)
    small = Image.fromarray(small)
    return np.array(small.resize((values.shape[1], values.shape[0]), Image.BILINEAR))


def find_card_regions(image):
    """Returns the regions (skimage regionprops) of the image that look like cards."""
    image = image.astype(float)
    gray = image.mean(axis=2)
    colourfulness = image.max(axis=2) - image.min(axis=2)  # 0 for grey/white/black pixels
    table_gray = table_value(gray)
    table_colourfulness = table_value(colourfulness)

    darker = table_gray - gray > 25  # pictures and frame lines on the cards are darker than the table
    brighter = gray - table_gray > 80  # a white card on a dark table (light reflections are only a bit brighter)
    colourful = colourfulness - table_colourfulness > 40  # e.g. the yellow card backs
    mask = darker | brighter | colourful

    mask = ndimage.binary_closing(mask, iterations=2)  # close small gaps in the frame lines

    mask = ndimage.binary_fill_holes(mask)  # the frame line around a card closes it -> one blob

    # Where the frame line has a gap (it is too faint, e.g. under the lamp), filling the holes
    # doesn't work and the blob is not solid. Such blobs are replaced by their convex hull (the
    # smallest convex shape around them), which is the full rectangle of the card again.
    filled = np.zeros(mask.shape, dtype=bool)
    for region in regionprops(label(mask)):
        top, left, bottom, right = region.bbox
        if region.solidity > 0.9:
            shape = region.image
        else:
            shape = region.image_convex
        filled[top:bottom, left:right] = filled[top:bottom, left:right] | shape
    mask = filled

    # shrink the blobs, so cards lying very close to each other (the skat) don't stick together
    mask = ndimage.binary_erosion(mask, iterations=EROSION)

    regions = []
    for region in regionprops(label(mask)):
        if region.area < 0.005 * gray.size:
            continue  # too small, just noise
        length, width = card_size(region)
        ratio = length / width
        y, x = region.centroid
        in_skat_area = which_player(x / gray.shape[1], y / gray.shape[0]) == "skat"
        if in_skat_area and ratio < 1.3:
            # the two skat cards lie side by side and touch each other -> split the blob
            regions = regions + split_in_half(region, mask.shape)
            continue
        if ratio < 1.3 or ratio > 2.3:
            continue  # not a card shape
        regions.append(region)
    return regions


def split_in_half(region, shape):
    """Splits a blob into a left and a right half (used for the two skat cards)."""
    top, left, bottom, right = region.bbox
    middle = (left + right) // 2
    halves = []
    for start, end in [(left, middle), (middle, right)]:
        half = np.zeros(shape, dtype=bool)
        half[top:bottom, start:end] = region.image[:, start - left:end - left]
        pieces = regionprops(label(half))
        halves.append(max(pieces, key=lambda piece: piece.area))
    return halves


def card_size(region):
    """Length and width of the card in pixels.
    For a filled rectangle, regionprops gives axis lengths that are 2/sqrt(3) times its sides
    (this follows from the formula for the variance of a uniform distribution).
    The erosion in find_card_regions took EROSION pixels off every side, so they are added back."""
    length = region.axis_major_length * math.sqrt(3) / 2 + 2 * EROSION
    width = region.axis_minor_length * math.sqrt(3) / 2 + 2 * EROSION
    return length, width


def cut_out_card(image, region, cut_margin=False):
    """Cuts one card out of the image, rotates it upright and resizes it.
    cut_margin=True also cuts off the white margin around the card (see load_references)."""
    y, x = region.centroid
    length, width = card_size(region)

    # a square piece of the image around the card centre, big enough for the card at any angle
    half = int(length)
    piece = Image.fromarray(image).crop((int(x) - half, int(y) - half, int(x) + half, int(y) + half))
    # rotate it, so the card stands upright in the middle of the piece
    piece = piece.rotate(-math.degrees(region.orientation), resample=Image.BILINEAR)
    # and cut out a rectangle of the card's size from the middle
    card = piece.crop((int(half - width / 2), int(half - length / 2), int(half + width / 2), int(half + length / 2)))

    if cut_margin:
        width, height = card.size
        card = card.crop((0.08 * width, 0.045 * height, 0.92 * width, 0.955 * height))

    card = card.resize((CARD_WIDTH, CARD_HEIGHT))

    card = np.array(card, dtype=float)
    # blur it a little, so that a card cut out a pixel or two off still matches its reference
    card = ndimage.gaussian_filter(card, sigma=(1, 1, 0))
    return card[BORDER:-BORDER, BORDER:-BORDER]


def load_references():
    """Loads all reference cards once (into references_dark_table and references_light_table)."""
    if len(references_dark_table) > 0:
        return
    paths = list(REFERENCES_DIR.glob("*/*.jpg")) + list(REFERENCES_DIR.glob("*/*.png"))
    for path in paths:
        name = path.stem  # e.g. "A_E"
        if name == "backside":
            continue  # card backs are found by their colour, see is_card_back()
        image = load_image(path)
        regions = find_card_regions(image)
        biggest = max(regions, key=lambda region: region.area)
        # The reference photos are taken on a dark table, so the white margin of the card is
        # part of the blob. On a light table the margin looks like the table and is not part
        # of the blob, so for the light table the margin is cut off.
        references_dark_table[name] = cut_out_card(image, biggest)
        references_light_table[name] = cut_out_card(image, biggest, cut_margin=True)


def is_card_back(card):
    """Card backs are yellow all over, the front of a card is mostly white.
    So if more than 60% of the card is colourful, it is lying face down."""
    colourfulness = card.max(axis=2) - card.min(axis=2)
    colourful_part = np.mean(colourfulness > 40)
    return colourful_part > 0.6


def similarity(card1, card2):
    """Correlation of the two colour images: 1 = identical, 0 = nothing in common.
    The mean of every colour channel is subtracted first, so a different lighting or white balance
    doesn't matter. The three channels are then compared together (not one by one), so the colour
    of the pictures still counts, e.g. red hearts vs. green leaves."""
    a = card1 - card1.mean(axis=(0, 1))
    b = card2 - card2.mean(axis=(0, 1))
    return np.sum(a * b) / np.sqrt(np.sum(a * a) * np.sum(b * b))


def recognize(card, light_table):
    """Returns the name of the most similar reference card and its score."""
    load_references()
    if light_table:
        references = references_light_table
    else:
        references = references_dark_table

    best_name = None
    best_score = -1
    for name, reference in references.items():
        upside_down = np.rot90(reference, 2)  # the card can lie either way round
        score = max(similarity(card, reference), similarity(card, upside_down))
        if score > best_score:
            best_name = name
            best_score = score
    return best_name, best_score


def which_player(x, y):
    """x, y = card centre as a fraction of the image size (0 to 1).
    The skat lies at the bottom in the middle (in front of the camera), the players sit
    left, top and right."""
    if y > 0.6 and abs(x - 0.5) < 0.25:
        return "skat"
    dx = x - 0.5
    dy = y - 0.5
    if -dy > abs(dx):
        return "top"
    if dx < 0:
        return "left"
    return "right"


def detect_cards(image):
    """Finds all cards in the image.

    Returns a list with one dictionary per card, for example:
        {"card": "A_E", "name": "Ass Eichel", "points": 11, "player": "left",
         "score": 0.93, "x": 0.21, "y": 0.48}
    "player" is "left", "top", "right" or "skat" (the two cards at the bottom).
    "card" is "backside" for a card lying face down.
    Blobs that don't look like any card (score below MIN_SCORE) are left out: usually that is a
    hand, or a card that is blurred because it is just being put down.
    "x" and "y" are the card centre as a fraction of the image width and height
    (without the black bars of the video).
    """
    image = load_image(image)
    height, width = image.shape[0], image.shape[1]
    light_table = np.median(image) > 100

    cards = []
    for region in find_card_regions(image):
        card_image = cut_out_card(image, region)
        y, x = region.centroid
        x = float(x / width)
        y = float(y / height)

        if is_card_back(card_image):
            card = {"card": "backside", "name": "backside", "points": 0}
            score = 1.0
        else:
            name, score = recognize(card_image, light_table)
            if score < MIN_SCORE:
                continue  # not a card (e.g. a hand) or a card we can't recognize
            rank, suit = name.split("_")
            card = {"card": name, "name": RANK_NAMES[rank] + " " + SUIT_NAMES[suit], "points": POINTS[rank]}

        card["player"] = which_player(x, y)
        card["score"] = round(float(score), 3)
        card["x"] = round(x, 3)
        card["y"] = round(y, 3)
        cards.append(card)
    return cards
