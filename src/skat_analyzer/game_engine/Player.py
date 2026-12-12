from enum import IntEnum
from typing import List

from Cards import Card
from Table import Table

import random

from skat_analyzer.game_engine.Declarations import Declarations, DeclarationsNull
from skat_analyzer.game_engine.GameModes import GameMode


class Postions(IntEnum):
    VORHAND = 0
    MITTELHAND = 1
    HINTERHAND = 2


class Player:

    def __init__(self, position: Postions):
        self.hand: List[Card] = []
        self.position = position
        self.tricks = []
        self.points = 0

    def play_card(self, lewa: List[Card]) -> Card:
        ## TODO tutaj logika wyboru karty
        ## gracz zagrywa co chce. to Table będzie określać czy może to zagrać i ewentualnie zwróci kartę do ręki gracza.
        ## powyższe podejście nie jest odpowiednie, bo Table nie wie jakie karty gracz ma w ręce. Gracz musi mieć
        ## informację o tym w jaką grę gra. Table określa na podstawie przebiegu partii czy nie nastąpiły wykroczenia.

        def czy_moge_zagrac_karte_x(x: Card, lewa: List[Card]) -> bool:
            if len(lewa) == 0:
                return True
            # if
            return True
            # return False

        while True:
            card = random.choice(self.hand)
            if not czy_moge_zagrac_karte_x(card, lewa):
                continue
            break
        self.hand.remove(card)
        return card

    def receive_cards(self, cards):
        self.hand = cards

    def respond(self) -> str | None:
        return random.choice([None, "YES"])

    def bid(self, last_bid, ladder) -> int | None:
        bid = random.choice(ladder)
        if bid != 0 and bid < last_bid:
            bid = random.choice(ladder)
        return bid

    def wants_take_skat(self) -> bool:
        return random.choice([True, False])

    def take_skat(self, skat: List[Card]):
        self.hand.extend(skat)
        choice1 = random.choice(self.hand)
        self.hand.remove(choice1)
        choice2 = random.choice(self.hand)
        self.hand.remove(choice2)
        return [choice1, choice2]

    def choose_game_mode(self) -> GameMode:
        return random.choice(list(GameMode))

    def choose_null_declaration(self) -> DeclarationsNull:
        return random.choice(list(DeclarationsNull))

    def choose_declaration(self) -> Declarations:
        return random.choice(list(Declarations))

    def clear_tricks(self):
        self.tricks.clear()

    def take_trick(self, trick: List[Card]):
        self.tricks.extend(trick)

    def shift_pozycji(self):
        self.position += 1
        if self.position > Postions.HINTERHAND:
            self.position = Postions.VORHAND
