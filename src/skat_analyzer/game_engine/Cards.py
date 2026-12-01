from dataclasses import dataclass
from enum import IntEnum


class Suit(IntEnum):
    SCHELLEN = 0
    HERZ = 1
    GRAS = 2
    EICHEL = 3


class Rank(IntEnum):
    SIEBEN = 0
    ACHT = 1
    NEUN = 2
    OBER = 3
    KONIG = 4
    ZEHN = 5
    ASS = 6
    UNTER = 7


CARD_POINTS = {
    Rank.SIEBEN: 0, Rank.ACHT: 0, Rank.NEUN: 0,
    Rank.UNTER: 2, Rank.OBER: 3, Rank.KONIG: 4,
    Rank.ZEHN: 10, Rank.ASS: 11
}


class GameMode(IntEnum):
    SCHELLEN = 9
    HERZ = 10
    GRAS = 11
    EICHEL = 12
    GRAND = 24
    NULL = 23


@dataclass(frozen=True)
class Card:
    suit: Suit
    rank: Rank

    @property
    def id(self) -> int:
        return 8 * self.suit + self.rank

    @classmethod
    def from_id(cls, card_id: int) -> "Card":
        return cls(Suit(card_id // 8), Rank(card_id % 8))

    def __repr__(self):
        suits = ["♦", "♥", "♠", "♣"]
        ranks = ["7", "8", "9", "O", "K", "10", "A", "U"]
        return f"{ranks[self.rank]}{suits[self.suit]}"
