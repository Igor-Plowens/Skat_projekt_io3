import unittest

from skat_analyzer.game_engine.Cards import Card, Suit, Rank
from skat_analyzer.game_engine.Spitzen import Rules
from skat_analyzer.game_engine.GameModes import GameMode


class MyTestCase(unittest.TestCase):
    def test_something(self):
        abc = Rules(GameMode.GRAND)
        hand = [Card(suit, rank) for suit in Suit for rank in Rank]
        out = abc.get_matadors(hand, [])
        self.assertEqual(4, out)  # add assertion here

    def test_eichel_with_11(self):
        abc = Rules(GameMode.EICHEL)
        hand = [Card(suit, rank) for suit in Suit for rank in Rank]
        out = abc.get_matadors(hand, [])
        self.assertEqual(11, out)  # add assertion here

    def test_eichel_with_10(self):
        abc = Rules(GameMode.EICHEL)
        hand = [Card(suit, rank) for suit in Suit for rank in Rank if rank != Rank.SIEBEN]
        out = abc.get_matadors(hand, [])
        self.assertEqual(10, out)  # add assertion here

    def test_eichel_without_1(self):
        abc = Rules(GameMode.EICHEL)
        hand = [Card(suit, rank) for suit in Suit for rank in Rank]
        hand.remove(Card(Suit.EICHEL, Rank.UNTER))
        print(hand)
        out = abc.get_matadors(hand, [])
        self.assertEqual(1, out)  # add assertion here


if __name__ == '__main__':
    unittest.main()
