# from skat_analyzer.game_engine.Bidding import Bidding
# from skat_analyzer.game_engine.Player import Player, Postions
#
#
# West = Player(Postions.VORHAND)
# East = Player(Postions.MITTELHAND)
# South = Player(Postions.HINTERHAND)
# Players = [West, East, South]
#
#
# ## rozdanie kart -- pomijane
#
# # #
# # licytacja
# # ##
# rozdanie1= Bidding()
# winner =rozdanie1.bid(West, East)
# winner =rozdanie1.bid(winner, South)
#
# winner.decide()
# winner.announce()
# """
# ustawia rodzaj gry
# """
#
#
# #właściwa część rozdania
# gracz = West
# past_tricks = []
# for i in range(10):
#     current_trick = []
#     for i in range(3):
#         karta, player = gracz.połóż_kartę()
#         current_trick.append((karta,player))
#         gracz = gracz.next
#
#     wygrywajacy_gracz = max(current_trick)
#     gracz = wygrywajacy_gracz
#     past_tricks.append(current_trick)
#
# count_points()
# podaj_zwyciezce()
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
