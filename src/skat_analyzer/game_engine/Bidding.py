from skat_analyzer.game_engine.Player import Player


class Bidding:

    def __init__(self):
        self.last_bid = 0
        self.bidding_ladder = Bidding.create_bidding_ladder()
        self.max_bid = 264

    @staticmethod
    def create_bidding_ladder():
        MIN_MULTIPLIER = 2
        MAX_MULTIPLIER = 18
        base_values = [9, 10, 11, 12]
        bids = set()
        for i in range(MIN_MULTIPLIER, MAX_MULTIPLIER + 1):
            for j in base_values:
                bids.add(i * j)

        nulls = [23, 35, 46, 59]
        for i in nulls:
            bids.add(i)

        remaining_Grands = [240, 264]
        for i in remaining_Grands:
            bids.add(i)
        bids.add(0)  # wartość odpowiadająca pas
        return list(bids)

    def bid(self, listener: Player, asker: Player):
        """"
        Może będzie statyczna?
        """
        while self.last_bid < self.max_bid:
            last_bid = asker.bid(self.last_bid, self.bidding_ladder)
            if last_bid is None:
                return listener, asker
            else:
                self.last_bid = last_bid
                if listener.respond() is None:
                    break
        return asker, listener

    @classmethod
    def reset_last_bid(cls):
        cls.last_bid = 0

# if __name__ == "__main__":
