from skat_analyzer.game_engine.Cards import Suit, Rank, Card
from skat_analyzer.game_engine.GameModes import GameMode


class Rules:
    UNTER_ORDER = {
        Suit.EICHEL: 0,
        Suit.GRAS: 1,
        Suit.HERZ: 2,
        Suit.SCHELLEN: 3
    }

    NORMAL_ORDER = {
        Rank.ASS: 0,
        Rank.ZEHN: 1,
        Rank.OBER: 2,
        Rank.UNTER: 3,
        Rank.KONIG: 4,
        Rank.NEUN: 5,
        Rank.ACHT: 6,
        Rank.SIEBEN: 7,
    }

    NULL_ORDER = {
        Rank.ASS: 0,
        Rank.KONIG: 1,
        Rank.OBER: 2,
        Rank.UNTER: 3,
        Rank.ZEHN: 4,
        Rank.NEUN: 5,
        Rank.ACHT: 6,
        Rank.SIEBEN: 7,
    }

    def __init__(self, gameMode: GameMode):
        self.gameMode = gameMode

    def is_trump(self, card) -> bool:
        if self.gameMode == GameMode.NULL:
            return False
        if card.rank == Rank.UNTER:
            return True
        if self.gameMode == GameMode.GRAND:
            return False
        if card.suit == self.gameMode - 9:
            return True
        return False

    def sorting_key(self, card: Card):
        if self.gameMode == GameMode.NULL:
            return card.suit, card.rank

        if card.rank == Rank.UNTER:
            return 0, card.suit

        if self.is_trump(card):
            return 1, card.rank

        return 2, card.suit, card.rank

    def sorted(self, cards):
        return sorted(cards, key=self.sorting_key)

    def get_matadors(self, hand, skat) -> int :
        temp = [Card(Suit.EICHEL, Rank.UNTER),
                Card(Suit.GRAS, Rank.UNTER),
                Card(Suit.HERZ, Rank.UNTER),
                Card(Suit.SCHELLEN, Rank.UNTER),
                # Card(None, Rank.ASS),
                # Card(None, Rank.ZEHN),
                # Card(None, Rank.KONIG),
                # Card(None, Rank.OBER),
                # Card(None, Rank.NEUN),
                # Card(None, Rank.ACHT),
                # Card(None, Rank.SIEBEN),
                ]
        matadors = 0
        if self.gameMode == GameMode.NULL:
            return matadors
        cards = hand + skat
        cards = self.sorted(cards)

        if cards[0].rank == Rank.UNTER and cards[0].suit == Suit.EICHEL:
            for i in temp:
                if cards[matadors] == i:
                    matadors += 1
                else:
                    return matadors
            for j in Rank:
                if cards[matadors].rank == j:
                    matadors += 1

        else:
            if cards[0].rank == Rank.UNTER:
                matadors = cards[0].suit
            elif self.is_trump(cards[0]):
                matadors = 4 + cards[0].rank
            else:
                matadors = 11





        if self.gameMode == GameMode.GRAND and matadors > 4:
            return 4

        return matadors
