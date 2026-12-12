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
        Rank.KONIG: 2,
        Rank.OBER: 3,
        Rank.NEUN: 4,
        Rank.ACHT: 5,
        Rank.SIEBEN: 6,
        Rank.UNTER: 7,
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

    def get_matadors(self, hand, skat) -> int:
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
        cards = self.sorted(cards) ## sortowanie w zależności od rodzaju gry

        if cards[0].rank == Rank.UNTER and cards[0].suit == Suit.EICHEL:  ## ze szczytami
            for i in temp:  ## zliczaj kolejne walety aż do brakującego
                if cards[matadors] == i:
                    matadors += 1
                else:
                    return matadors
            for j in Rank:  ## zliczaj kolejne karty atutowe aż do brakującej
                if cards[matadors].rank == j:
                    matadors += 1  ## do sprawdzenia
                else:
                    break

        else:  ## bez szczytów
            if cards[0].rank == Rank.UNTER:  ## jeżeli najstarszy posiadany atut to walet
                matadors = cards[0].suit  ## liczba szczytów odpowiada numerowi waleta (numerowi koloru), najsiliniejy
                # - 0, najsłabszy - 3
            elif self.is_trump(cards[0]):  ## jeżeli pierwsza karta jest atutowa, zwróć rank tej karty+4,
                matadors = 4 + cards[0].rank
            else:  ## gra bez 11
                matadors = 11

        if self.gameMode == GameMode.GRAND and matadors > 4:  ## sprowadź wartość do max 4 przy Grand
            return 4

        return matadors
