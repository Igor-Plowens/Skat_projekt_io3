from dataclasses import dataclass
from enum import IntEnum, Enum
from random import shuffle
from select import select


class Suit(IntEnum):
    EICHEL = 0
    GRAS = 1
    HERZ = 2
    SCHELLEN = 3

    def __repr__(self) -> str:
        return self.name


class Rank(IntEnum):
    ASS = 0
    ZEHN = 1
    KONIG = 2
    OBER = 3
    NEUN = 4
    ACHT = 5
    SIEBEN = 6
    UNTER = 7

    def __repr__(self) -> str:
        return self.name


CARD_POINTS = {
    Rank.SIEBEN: 0, Rank.ACHT: 0, Rank.NEUN: 0,
    Rank.UNTER: 2, Rank.OBER: 3, Rank.KONIG: 4,
    Rank.ZEHN: 10, Rank.ASS: 11
}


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

    def __repr__(self) -> str:
        return self.suit.name + ' ' + self.rank.name


class Deck:
    def __init__(self):
        self.cards = [Card(suit, rank) for suit in Suit for rank in Rank]

    def shuffle(self):
        shuffle(self.cards)

    def deal(self):
        hands = [self.cards[i * 10:i * 10 + 10] for i in range(3)]
        skat = self.cards[30:32]
        return hands, skat
