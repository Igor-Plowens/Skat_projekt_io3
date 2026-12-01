from enum import IntEnum

from Cards import Card
from Table import Table


class Postions(IntEnum):
    VORHAND = 0
    MITTELHAND = 1
    HINTERHAND = 2


class Player:

    def __init__(self, position: Postions):
        self.hand = None
        self.position = position

    def play_card(self, card: Card):
        Table.current_trick.append(card)


    def receive_cards(self, cards):
        self.hand = cards

    def respond(self):
        return None

    def bid(self):
        input("podaj bid")
        return None
