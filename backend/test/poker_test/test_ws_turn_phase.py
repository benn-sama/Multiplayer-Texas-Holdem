"""
WebSocket Turn Enforcement and Phase Broadcast Tests

Tests to verify only eligible players are prompted for actions within the game
and community cards are shown correctly throughout each phase in the game.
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
### Turn Enforcement Tests  ########


def test_ws_only_active_player_can_act():
    """Folded players should not be prompted for action."""
    game = make_ws_game(Flop(), player_count=3)
    game.community_cards = [game.deck.draw() for _ in range(3)]

    # Player 0 folds, only 1 and 2 should act
    game.action_queue = [
        (0, PlayerAction.FOLD, 0),
        (1, PlayerAction.CHECK, 0),
        (2, PlayerAction.CHECK, 0),
    ]

    game.start_betting_round()

    assert game.players[0].status == PlayerStatus.FOLDED
    assert game.players[1].status == PlayerStatus.ACTIVE
    assert game.players[2].status == PlayerStatus.ACTIVE


def test_ws_all_in_player_not_prompted():
    """All-in players should not be prompted for further action."""
    game = make_ws_game(Flop(), player_count=3, chips=100)
    game.community_cards = [game.deck.draw() for _ in range(3)]

    game.action_queue = [
        (0, PlayerAction.ALL_IN, 0),
        (1, PlayerAction.CALL, 0),
        (2, PlayerAction.CALL, 0),
    ]

    game.start_betting_round()

    assert game.players[0].status == PlayerStatus.ALL_IN
    # Player 0 should not have been asked to act again


####################################

####################################
### Phase Transition Broadcasts ####


def test_ws_flop_broadcast_includes_community_cards():
    """Flop phase should broadcast 3 community cards."""
    game = make_ws_game(Flop(), player_count=2)

    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
    ]

    game._phase.start()

    assert len(game.community_cards) == 3

    phase_changes = [b for b in game.state_broadcasts if b["type"] == "phase_change"]
    assert len(phase_changes) > 0
    assert phase_changes[-1]["phase"] == "Turn"
    assert len(phase_changes[-1]["community_cards"]) == 3


def test_ws_turn_broadcast_includes_fourth_card():
    """Turn phase should broadcast the 4th community card."""
    game = make_ws_game(Turn(), player_count=2)
    game.community_cards = [game.deck.draw() for _ in range(3)]

    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
    ]

    game._phase.start()

    assert len(game.community_cards) == 4

    phase_changes = [b for b in game.state_broadcasts if b["type"] == "phase_change"]
    assert phase_changes[-1]["phase"] == "River"
    assert len(phase_changes[-1]["community_cards"]) == 4


def test_ws_river_broadcast_includes_fifth_card():
    """River phase should broadcast the 5th community card."""
    game = make_ws_game(River(), player_count=2)
    game.community_cards = [game.deck.draw() for _ in range(4)]

    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
    ]

    game._phase.start()

    assert len(game.community_cards) == 5

    phase_changes = [b for b in game.state_broadcasts if b["type"] == "phase_change"]
    assert phase_changes[-1]["phase"] == "Showdown"
    assert len(phase_changes[-1]["community_cards"]) == 5


####################################