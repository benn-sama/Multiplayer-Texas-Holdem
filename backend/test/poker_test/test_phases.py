from poker.betting import BettingRound, PlayerAction
from poker.card import Card, Rank, Suit
from poker.deck import Deck
from poker.poker_player import PokerPlayer
from poker.poker_game import PokerGame
from poker.phases import PreFlop, Flop, Turn, River, Showdown

####################################
########## Test Helpers  ###########


def make_players(count=3, chips=1000):
    return [PokerPlayer(id=i, seat_position=i, chips=chips) for i in range(count)]


class AutoCheckBettingRound(BettingRound):
    def _get_player_action(self, player: PokerPlayer) -> tuple[PlayerAction, int]:
        if self.game.current_bet != player.current_bet:
            return (PlayerAction.CALL, 0)
        return (PlayerAction.CHECK, 0)


class NoActionPokerGame(PokerGame):
    def start_betting_round(self, starting_player_index: int = 0) -> None:
        AutoCheckBettingRound(self, starting_player_index).run()


def make_game_at_phase(phase, player_count=3):
    players = make_players(player_count)
    game = NoActionPokerGame(phase, players)
    game.deck = Deck()
    return game


####################################

####################################
###### Pre Flop Phase Tests  #######


def test_preflop_deals_two_cards_to_each_player():
    game: PokerGame = make_game_at_phase(PreFlop())
    game._phase.start()

    for player in game.players:
        assert len(player.hole_cards) == 2
        assert all(isinstance(c, Card) for c in player.hole_cards)


def test_preflop_transitionns_to_flop():
    game = make_game_at_phase(PreFlop())
    game._phase.start()

    assert isinstance(game._phase, Flop)


def test_preflop_removes_cards_from_deck():
    game = make_game_at_phase(PreFlop())
    game._phase.start()

    assert len(game.deck.cards) == 46
    # Since there's 3 players that would be 52 - 6 = 46.


def test_preflop_posts_blinds_correctly():
    game = make_game_at_phase(PreFlop(), player_count=3)
    game.small_blind = 1
    game.big_blind = 2

    sb_index: int = (game.dealer_index + 1) % len(game.players)
    bb_index: int = (game.dealer_index + 2) % len(game.players)
    sb_player: PokerPlayer = game.players[sb_index]
    bb_player: PokerPlayer = game.players[bb_index]

    starting_chips = {p.id: p.chips for p in game.players}

    game._phase.start()

    assert sb_player.chips == starting_chips[sb_player.id] - game.big_blind
    assert bb_player.chips == starting_chips[bb_player.id] - game.big_blind

    assert game.pots[-1].amount == game.big_blind * len(game.players)


####################################

####################################
######## Flop Phase Tests  #########


def test_flop_deals_three_community_cards():
    game = make_game_at_phase(Flop())
    game._phase.start()

    assert len(game.community_cards) == 3
    assert all(isinstance(c, Card) for c in game.community_cards)


def test_flop_burns_one_card():
    game = make_game_at_phase(Flop())
    inital_count = len(game.deck.cards)
    game._phase.start()

    assert len(game.deck.cards) == inital_count - 4


def test_flop_transitions_to_turn():
    game = make_game_at_phase(Flop())
    game._phase.start()

    assert isinstance(game._phase, Turn)


####################################

####################################
######## Turn Phase Tests  #########


def test_turn_deals_one_community_card():
    game = make_game_at_phase(Turn())
    # There would already be 3 cards on the table on the game so this simulates that there is.
    game.community_cards = [game.deck.draw() for _ in range(3)]
    game._phase.start()

    assert len(game.community_cards) == 4


def test_turn_burns_one_card():
    game = make_game_at_phase(Turn())
    game.community_cards = [game.deck.draw() for _ in range(3)]
    inital_count = len(game.deck.cards)
    game._phase.start()

    # Stating that 2 cards should've been burned.
    assert len(game.deck.cards) == inital_count - 2


def test_turn_transition_to_river():
    game = make_game_at_phase(Turn())
    game.community_cards = [game.deck.draw() for _ in range(3)]
    game._phase.start()

    assert isinstance(game._phase, River)


####################################

####################################
######## River Phase Tests  ########


def test_river_deals_one_community_card():
    game = make_game_at_phase(River())
    game.community_cards = [game.deck.draw() for _ in range(4)]
    game._phase.start()
    # There should only be 5 cards at this point in the game.
    assert len(game.community_cards) == 5


def test_river_burns_one_card():
    game = make_game_at_phase(River())
    game.community_cards = [game.deck.draw() for _ in range(4)]
    inital_count = len(game.deck.cards)
    game._phase.start()

    # Burn one card then dish out one
    assert len(game.deck.cards) == inital_count - 2


def test_river_transitions_to_showdown():
    game = make_game_at_phase(River())
    game.community_cards = [game.deck.draw() for _ in range(4)]
    game._phase.start()

    assert isinstance(game._phase, Showdown)


####################################

####################################
##### Showdown Phase Tests  ########


def test_showdown_single_active_player_wins_pot():
    game = make_game_at_phase(Showdown(), player_count=3)
    game.pots[-1].amount = 500

    # Fold the player besides one
    game.players[1].fold()
    game.players[2].fold()

    game._phase.start()

    # player(0) wins all the chips
    assert game.players[0].chips == 1500
    assert game.pots[-1].amount == 0


def test_showdown_best_hand_wins():
    game = make_game_at_phase(Showdown(), player_count=2)
    game.pots[-1].amount = 200

    # Set up community cards
    game.community_cards = [
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
        Card(rank=Rank.THREE, suit=Suit.CLUBS),
        Card(rank=Rank.SEVEN, suit=Suit.HEARTS),
        Card(rank=Rank.NINE, suit=Suit.SPADES),
        Card(rank=Rank.JACK, suit=Suit.DIAMONDS),
    ]

    # Player 0 has a pair of aces
    game.players[0].hole_cards = [
        Card(rank=Rank.ACE, suit=Suit.SPADES),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]

    # Player 1 has a pair of fours
    game.players[1].hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.SPADES),
        Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    ]

    game._phase.start()

    assert game.players[0].chips == 1200  # 1000 + 200 pot
    assert game.players[1].chips == 1000  # Remains unchanged
    assert game.pots[-1].amount == 0


def test_showdown_split_pot_on_tie():
    game = make_game_at_phase(Showdown(), player_count=2)
    game.pots[-1].amount = 200

    # Community cards make the best hand for both
    game.community_cards = [
        Card(rank=Rank.TEN, suit=Suit.HEARTS),
        Card(rank=Rank.JACK, suit=Suit.HEARTS),
        Card(rank=Rank.QUEEN, suit=Suit.HEARTS),
        Card(rank=Rank.KING, suit=Suit.HEARTS),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]

    # Both players have low cards - royal flush is already on the table
    game.players[0].hole_cards = [
        Card(rank=Rank.TWO, suit=Suit.SPADES),
        Card(rank=Rank.THREE, suit=Suit.SPADES),
    ]

    game.players[1].hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.CLUBS),
        Card(rank=Rank.FIVE, suit=Suit.CLUBS),
    ]

    game._phase.start()

    assert game.players[0].chips == 1100
    assert game.players[1].chips == 1100
    assert game.pots[-1].amount == 0


def test_showdown_odd_pot_remainder_goes_to_first_winner():
    game = make_game_at_phase(Showdown(), player_count=2)
    game.pots[-1].amount = 203  # Will be remainder since it's odd

    # Royal flush on board again
    game.community_cards = [
        Card(rank=Rank.TEN, suit=Suit.HEARTS),
        Card(rank=Rank.JACK, suit=Suit.HEARTS),
        Card(rank=Rank.QUEEN, suit=Suit.HEARTS),
        Card(rank=Rank.KING, suit=Suit.HEARTS),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]

    game.players[0].hole_cards = [
        Card(rank=Rank.TWO, suit=Suit.SPADES),
        Card(rank=Rank.THREE, suit=Suit.SPADES),
    ]

    game.players[1].hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.CLUBS),
        Card(rank=Rank.FIVE, suit=Suit.CLUBS),
    ]

    game._phase.start()

    assert game.players[0].chips == 1102
    assert game.players[1].chips == 1101
    assert game.pots[-1].amount == 0


####################################

####################################
###### Full Game Flow Test  ########


def test_full_game_preflop_through_showdown():
    # Run all phasses sequentially to verify the game is running properly.#
    players = make_players(2, chips=1000)
    game = NoActionPokerGame(PreFlop(), players)
    game.deck = Deck()
    game.pots[-1].amount = 100

    # Pre flop -> Flop
    game._phase.start()
    assert isinstance(game._phase, Flop)
    assert all(len(p.hole_cards) == 2 for p in game.players)

    # Flop -> Turn
    game._phase.start()
    assert isinstance(game._phase, Turn)
    assert len(game.community_cards) == 3

    # Turn -> River
    game._phase.start()
    assert isinstance(game._phase, River)
    assert len(game.community_cards) == 4

    # River -> Showdown
    game._phase.start()
    assert isinstance(game._phase, Showdown)
    assert len(game.community_cards) == 5

    # Showdown terminates
    game._phase.start()
    assert game.pots[-1].amount == 0

    # Total chips in play should be conserved
    total_chips = sum(p.chips for p in game.players)
    assert total_chips == 2100


####################################
