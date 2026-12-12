import math
from typing import List

from skat_analyzer.game_engine import Spitzen
from skat_analyzer.game_engine.Declarations import DeclarationsNull, Declarations
from skat_analyzer.game_engine.GameModes import GameMode
from skat_analyzer.game_engine.Player import Player, Postions
from skat_analyzer.game_engine.Cards import Deck, Card, CARD_POINTS, Rank
from skat_analyzer.game_engine.Bidding import Bidding
import random

from skat_analyzer.game_engine.Spitzen import Rules


def find_player_on_position(players: List[Player], position: Postions):
    for player in players:
        if player.position == position:
            return player
    return players[0]  ## żeby uniknąć ostrzeżeń (uwaga! może powodować problemy) TODO


def shift_pozycji(players: List[Player]):
    for player in players:
        player.shift_pozycji()


def wybierz_indeks_najsilniejszej_karty_w_lewie(lewa: List[Card], rules: Rules) -> int:
    out = 0
    if rules.gameMode == GameMode.NULL:
        for i in range(1, 3):
            if lewa[i].suit == lewa[0].suit and lewa[i].rank > lewa[0].rank:
                out = i

        pass
    else:
        ## znajdź najsilniejszego waleta
        karta = None
        for i in range(3):
            if lewa[i].rank == Rank.UNTER:
                if karta is None:
                    karta = lewa[i]
                elif karta.suit > lewa[i].suit:
                    karta = lewa[i]
                    out = i
        if karta:
            return out
        ## jak nie ma to najsilniejszy atut
        for i in range(3):
            if rules.is_trump(lewa[i]):
                if karta is None:
                    karta = lewa[i]
                elif Rules.NORMAL_ORDER[lewa[i].rank] < Rules.NORMAL_ORDER[karta.rank]:
                    karta = lewa[i]
                    out = i
        if karta:
            return out
        ## najsilniejsza karta w kolorze wyjścia
        karta = lewa[0]
        for i in range(1, 3):
            if lewa[i].suit == karta.suit and Rules.NORMAL_ORDER[lewa[i].rank] < Rules.NORMAL_ORDER[karta.rank]:
                karta = lewa[i]
                out = i

    return out


random.seed(42)
liczba_rozdan = 3

players = [west := Player(Postions.VORHAND),
           north := Player(Postions.MITTELHAND),
           east := Player(Postions.HINTERHAND)]

deck = Deck()
bidding = Bidding()

for i in range(liczba_rozdan):
    ## rozdanie kart
    shift_pozycji(players)
    bidding.reset_last_bid()
    deck.shuffle()
    hands, skat = deck.deal()
    west.receive_cards(hands[0])
    north.receive_cards(hands[1])
    east.receive_cards(hands[2])
    ## end rozdanie kart

    ##znajdź zadka, środka i przodka
    vorhand = find_player_on_position(players, Postions.VORHAND)
    mittelhand = find_player_on_position(players, Postions.MITTELHAND)
    hinterhand = find_player_on_position(players, Postions.HINTERHAND)
    ## end znajdź zadka, środka i przodka

    ## wyłoń rozgrywającego
    opponents: List[Player] = []
    rozgrywajacy, opponent1 = bidding.bid(vorhand, mittelhand)
    opponents.append(opponent1)
    rozgrywajacy, opponent2 = bidding.bid(rozgrywajacy, hinterhand)
    opponents.append(opponent2)
    if rozgrywajacy.position == Postions.VORHAND and bidding.last_bid == 0:
        ## środek i zadek spasowali od razu
        if rozgrywajacy.respond(bidding.last_bid) is None:
            ## wszyscy spasowali, przejście do następnego rozdania
            continue
    ## end wyłoń rozgrywającego

    ## czy wziąć skata?
    skat_taken = False
    if rozgrywajacy.wants_take_skat():
        skat = rozgrywajacy.take_skat(skat)
        skat_taken = True
    ## end czy wziąć skata?

    ## wybierz grę
    game_mode = rozgrywajacy.choose_game_mode()
    rules = Rules(game_mode)
    declaration = DeclarationsNull.NoAdditional
    if game_mode != GameMode.NULL:
        if not skat_taken:
            declaration = rozgrywajacy.choose_declaration()
    else:
        declaration = rozgrywajacy.choose_null_declaration()
    ## end wybierz grę
    print("Kontrakt: ", game_mode.name)
    print("Wartość w licytacji: ", bidding.last_bid)
    ## zachowaj startową rękę rozgrywającego
    starting_hand = rozgrywajacy.hand.copy()
    ## end zachowaj startową rękę rozgrywającego

    ## właściwa część rozdania
    lewa = []
    lewa.append(vorhand.play_card(lewa))
    lewa.append(mittelhand.play_card(lewa))
    lewa.append(hinterhand.play_card(lewa))

    indeks = wybierz_indeks_najsilniejszej_karty_w_lewie(lewa, rules)
    players[indeks].take_trick(lewa.copy())
    print(lewa)
    lewa.clear()
    for j in range(9):
        for k in range(3):
            lewa.append(players[indeks].play_card(lewa))
            print("Wykłada: ", players[indeks].position, end=' ')
            indeks += 1
            if indeks == 3:
                indeks = 0
        indeks = wybierz_indeks_najsilniejszej_karty_w_lewie(lewa, rules)
        players[indeks].take_trick(lewa.copy())
        print(lewa)
        lewa.clear()
    ## end właściwa część rozdania

    ## obliczanie wyniku
    game_value = None
    wygrana = True
    if game_mode == GameMode.NULL:
        if skat_taken:
            if declaration == DeclarationsNull.Ouvert:
                game_value = 46
            else:
                game_value = 23
        else:
            if declaration == DeclarationsNull.Ouvert:
                game_value = 59
            else:
                game_value = 35

        if len(rozgrywajacy.tricks) != 0:
            wygrana = False


    else:

        ## policz oczka w kartach
        karty: List[Card] = rozgrywajacy.tricks
        karty.extend(skat)
        oczka = sum([CARD_POINTS[karta.rank] for karta in karty])
        if oczka < 61:
            wygrana = False
        ## end policz oczka w kartach

        ## czy wystąpił krawiec? albo szwarc?
        schneider = oczka >= 90 or oczka <= 30
        schwarz = len(karty) == 32 or len(karty) == 2
        ## end czy wystąpił krawiec? albo szwarc?

        multiplier = rules.get_matadors(starting_hand, skat)
        if not skat_taken:
            multiplier += 1
        multiplier += declaration.value
        if declaration < Declarations.Schneider and schneider:
            multiplier += 1
        if declaration < Declarations.Schwarz and schwarz:
            multiplier += 1

        if declaration == Declarations.Schneider and not schneider:
            wygrana = False
        elif declaration in (Declarations.Schwarz, Declarations.Ouvert) and not schwarz:
            wygrana = False

        faktyczna_wartosc_rozegranej_gry = game_mode.value * multiplier
        minimalna_oczekiwana_wartosc_gry = bidding.last_bid  ## wynika z licytacji
        ## sprawdź przelicytowanie
        if faktyczna_wartosc_rozegranej_gry < minimalna_oczekiwana_wartosc_gry:
            wygrana = False
        game_value = max(faktyczna_wartosc_rozegranej_gry,
                         math.ceil(minimalna_oczekiwana_wartosc_gry / game_mode.value) * game_mode.value)
        ## end sprawdź przelicytowanie
    if not wygrana:
        rozgrywajacy.points -= 2 * game_value + 50
        for op in opponents:
            op.points += 40
    else:
        rozgrywajacy.points += game_value + 50
    ## end obliczanie wyniku
    print("Punkty:", rozgrywajacy.points)
    print(starting_hand)
    print(skat)

# print(west.hand)
# print(north.hand)
# print(east.hand)
