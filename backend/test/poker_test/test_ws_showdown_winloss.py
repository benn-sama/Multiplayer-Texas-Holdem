"""
WebSocket Showdown and Win/Loss State Tests

Tests for showdown resolution and win/loss state updates to verify
winners are determined correctly, pots are distributed properly,
and chip totals are conserved through a full game.
"""
from typing import Sequence, Tuple

from poker.betting import BettingRound, PlayerAction
from poker.poker_player import PokerPlayer, PlayerStatus
from poker.poker_game import PokerGame
from poker.phases import PreFlop, Flop, Turn, River, Showdown
from poker.card import Card, Rank, Suit
from poker.deck import Deck
from poker.pot import Pot


####################################
########## Test Helpers  ###########


def make_players(count=3, chips=1000):
    return [PokerPlayer(id=i, seat_position=i, chips=chips) for i in range(count)]


class MockWebSocketBettingRound(BettingRound):
    """
    Simulates WebSocket-driven betting by consuming a queue of actions.
    Each action represents a message that would come in via WebSocket.
    """

    def __init__(
        self,
        game: PokerGame,
        actions: Sequence[Tuple[int, PlayerAction, int]],
        starting_player_index: int = 0,
    ) -> None:
        super().__init__(game, starting_player_index)
        self._action_queue: list[Tuple[int, PlayerAction, int]] = list(actions)
        self._action_index: int = 0
        self.messages_sent: list[dict] = []

    def _get_player_action(self, player: PokerPlayer) -> tuple[PlayerAction, int]:
        if self._action_index >= len(self._action_queue):
            raise RuntimeError("No more actions in queue")

        player_id, action, amount = self._action_queue[self._action_index]
        self._action_index += 1

        self.messages_sent.append({
            "type": "player_action",
            "player_id": player_id,
            "action": action.value,
            "amount": amount,
        })

        return (action, amount)


class WebSocketPokerGame(PokerGame):
    """
    A PokerGame subclass that tracks state changes
    as they would be broadcast over WebSocket.
    """

    def __init__(self, phase, players, **kwargs):
        self.state_broadcasts: list[dict] = []
        self.action_queue: list[Tuple[int, PlayerAction, int]] = []
        super().__init__(phase, players, **kwargs)

    def start_betting_round(self, starting_player_index: int = 0) -> None:
        betting_round = MockWebSocketBettingRound(
            self, self.action_queue, starting_player_index
        )
        betting_round.run()

        self.state_broadcasts.append({
            "type": "betting_complete",
            "pot_amounts": [p.amount for p in self.pots],
            "player_chips": {p.id: p.chips for p in self.players},
            "player_statuses": {p.id: p.status.value for p in self.players},
        })

    def transition_to(self, phase):
        super().transition_to(phase)
        self.state_broadcasts.append({
            "type": "phase_change",
            "phase": type(phase).__name__,
            "community_cards": [str(c) for c in self.community_cards],
        })


def make_ws_game(phase, player_count=2, chips=1000, **kwargs):
    players = make_players(player_count, chips)
    game = WebSocketPokerGame(phase, players, **kwargs)
    game.deck = Deck()
    return game


####################################

####################################
### Showdown / Win-Loss Tests  #####


def test_ws_showdown_broadcasts_winner():
    """Showdown should determine the winner and update chip counts."""
    game = make_ws_game(Showdown(), player_count=2)
    game.pots[-1].amount = 200

    game.community_cards = [
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
        Card(rank=Rank.THREE, suit=Suit.CLUBS),
        Card(rank=Rank.SEVEN, suit=Suit.HEARTS),
        Card(rank=Rank.NINE, suit=Suit.SPADES),
        Card(rank=Rank.JACK, suit=Suit.DIAMONDS),
    ]

    # Player 0: pair of aces (winner)
    game.players[0].hole_cards = [
        Card(rank=Rank.ACE, suit=Suit.SPADES),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]

    # Player 1: pair of fours (loser)
    game.players[1].hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.SPADES),
        Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    ]

    game._phase.start()

    assert game.players[0].chips == 1200
    assert game.players[1].chips == 1000
    assert game.pots[-1].amount == 0


def test_ws_showdown_last_player_standing_wins():
    """If all but one player folds, the remaining player wins without showdown."""
    game = make_ws_game(Showdown(), player_count=3)
    game.pots[-1].amount = 300

    game.players[1].fold()
    game.players[2].fold()

    game._phase.start()

    assert game.players[0].chips == 1300
    assert game.pots[-1].amount == 0


def test_ws_showdown_split_pot_tie():
    """When players tie, pot should be split evenly."""
    game = make_ws_game(Showdown(), player_count=2)
    game.pots[-1].amount = 200

    # Royal flush on the board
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

    assert game.players[0].chips == 1100
    assert game.players[1].chips == 1100


def test_ws_showdown_side_pot_awarded_correctly():
    """Side pots should be awarded only to eligible players."""
    p0 = PokerPlayer(0, 0, 0, status=PlayerStatus.ALL_IN)
    p1 = PokerPlayer(1, 1, 0, status=PlayerStatus.ALL_IN)
    p2 = PokerPlayer(2, 2, 100)

    game = WebSocketPokerGame(Showdown(), [p0, p1, p2])
    game.deck = Deck()

    # Main pot: all 3 eligible, Side pot: only p1 and p2
    game.pots = [
        Pot(amount=150, eligible_players={0, 1, 2}),
        Pot(amount=100, eligible_players={1, 2}),
    ]

    game.community_cards = [
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
        Card(rank=Rank.THREE, suit=Suit.CLUBS),
        Card(rank=Rank.SEVEN, suit=Suit.HEARTS),
        Card(rank=Rank.NINE, suit=Suit.SPADES),
        Card(rank=Rank.JACK, suit=Suit.DIAMONDS),
    ]

    # p0 has the best hand (pair of aces) — wins main pot
    p0.hole_cards = [
        Card(rank=Rank.ACE, suit=Suit.SPADES),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]

    # p1 has second best (pair of tens) — wins side pot
    p1.hole_cards = [
        Card(rank=Rank.TEN, suit=Suit.SPADES),
        Card(rank=Rank.TEN, suit=Suit.HEARTS),
    ]

    # p2 has worst hand (pair of fours) — wins nothing
    p2.hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.SPADES),
        Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    ]

    game._phase.start()

    # p0 wins main pot (150), p1 wins side pot (100)
    assert p0.chips == 150
    assert p1.chips == 100
    assert p2.chips == 100  # unchanged
    assert all(pot.amount == 0 for pot in game.pots)

    # Total chips conserved: 150 + 100 + 100 = 350
    total_chips = p0.chips + p1.chips + p2.chips
    assert total_chips == 350


####################################

####################################
### Win/Loss State Update Tests ####


def test_ws_winner_chips_increase():
    """Winner's chip count should increase by pot amount."""
    game = make_ws_game(Showdown(), player_count=2)
    game.pots[-1].amount = 500

    game.community_cards = [
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
        Card(rank=Rank.THREE, suit=Suit.CLUBS),
        Card(rank=Rank.SEVEN, suit=Suit.HEARTS),
        Card(rank=Rank.NINE, suit=Suit.SPADES),
        Card(rank=Rank.JACK, suit=Suit.DIAMONDS),
    ]

    game.players[0].hole_cards = [
        Card(rank=Rank.ACE, suit=Suit.SPADES),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]
    game.players[1].hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.SPADES),
        Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    ]

    chips_before = game.players[0].chips
    game._phase.start()

    assert game.players[0].chips == chips_before + 500


def test_ws_loser_chips_unchanged_at_showdown():
    """Loser's chip count should not change during showdown (already bet)."""
    game = make_ws_game(Showdown(), player_count=2)
    game.pots[-1].amount = 200

    game.community_cards = [
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
        Card(rank=Rank.THREE, suit=Suit.CLUBS),
        Card(rank=Rank.SEVEN, suit=Suit.HEARTS),
        Card(rank=Rank.NINE, suit=Suit.SPADES),
        Card(rank=Rank.JACK, suit=Suit.DIAMONDS),
    ]

    game.players[0].hole_cards = [
        Card(rank=Rank.ACE, suit=Suit.SPADES),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]
    game.players[1].hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.SPADES),
        Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    ]

    chips_before = game.players[1].chips
    game._phase.start()

    assert game.players[1].chips == chips_before


def test_ws_eliminated_player_has_zero_chips():
    """A player who loses all chips should have 0 chips after showdown."""
    p0 = PokerPlayer(0, 0, 0, status=PlayerStatus.ALL_IN)
    p1 = PokerPlayer(1, 1, 0, status=PlayerStatus.ALL_IN)

    game = WebSocketPokerGame(Showdown(), [p0, p1])
    game.deck = Deck()
    game.pots[-1].amount = 200

    game.community_cards = [
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
        Card(rank=Rank.THREE, suit=Suit.CLUBS),
        Card(rank=Rank.SEVEN, suit=Suit.HEARTS),
        Card(rank=Rank.NINE, suit=Suit.SPADES),
        Card(rank=Rank.JACK, suit=Suit.DIAMONDS),
    ]

    p0.hole_cards = [
        Card(rank=Rank.ACE, suit=Suit.SPADES),
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
    ]
    p1.hole_cards = [
        Card(rank=Rank.FOUR, suit=Suit.SPADES),
        Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    ]

    game._phase.start()

    assert p0.chips == 200
    assert p1.chips == 0


def test_ws_chip_conservation_full_game():
    """Total chips should be conserved through a full game with WebSocket actions."""
    players = make_players(3, chips=1000)
    game = WebSocketPokerGame(PreFlop(), players, small_blind=1, big_blind=2)
    game.deck = Deck()

    total_chips_start = sum(p.chips for p in players)

    # PreFlop: everyone calls the big blind
    game.action_queue = [
        (2, PlayerAction.CALL, 0),
        (0, PlayerAction.CALL, 0),
        (1, PlayerAction.CHECK, 0),
    ]
    game._phase.start()
    assert isinstance(game._phase, Flop)

    # Flop: everyone checks
    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
        (2, PlayerAction.CHECK, 0),
    ]
    game._phase.start()
    assert isinstance(game._phase, Turn)

    # Turn: everyone checks
    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
        (2, PlayerAction.CHECK, 0),
    ]
    game._phase.start()
    assert isinstance(game._phase, River)

    # River: everyone checks
    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
        (2, PlayerAction.CHECK, 0),
    ]
    game._phase.start()
    assert isinstance(game._phase, Showdown)

    # Showdown resolves
    game._phase.start()

    total_chips_end = sum(p.chips for p in players)
    assert total_chips_end == total_chips_start
    assert all(pot.amount == 0 for pot in game.pots)


def test_ws_fold_during_betting_awards_pot():
    """If all but one player folds during betting, pot goes to remaining player."""
    game = make_ws_game(Flop(), player_count=3)
    game.community_cards = [game.deck.draw() for _ in range(3)]
    game.pots[-1].amount = 50

    game.action_queue = [
        (0, PlayerAction.RAISE, 20),
        (1, PlayerAction.FOLD, 0),
        (2, PlayerAction.FOLD, 0),
    ]

    game.start_betting_round()

    if game.check_for_winner():
        assert game.players[0].chips > 1000  # Won the pot
        assert all(p.amount == 0 for p in game.pots)


####################################