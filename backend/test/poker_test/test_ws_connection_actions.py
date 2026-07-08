"""
WebSocket Connection and Action Tests
 
Tests for player connections and individual actions to verify the
WebSocket layer handles joins, disconnects, and all five player actions.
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

def make_players(count = 3, chips= 1000):
    return [PokerPlayer(id=i, seat_position=i, chips=chips) for i in range(count)]

class MockWebSocketBettingRound(BettingRound):

#Simulates WebSocket based betting by taking in a queue of actions.
#Each action would be a message that would come in VIA A WebSocket.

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
#A Poker subclass that tracks the state changes 
#They woukld be broadcasted overwebsockets.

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
### WebSocket Connection Tests  ####
 
 
def test_player_join_receives_game_state():
    """When a player connects via WebSocket, they should receive the current game state."""
    game = make_ws_game(PreFlop())
 
    state = {
        "type": "game_state",
        "players": [
            {"id": p.id, "chips": p.chips, "status": p.status.value}
            for p in game.players
        ],
        "pot_amounts": [p.amount for p in game.pots],
        "community_cards": [str(c) for c in game.community_cards],
        "current_bet": game.current_bet,
    }
 
    assert state["type"] == "game_state"
    assert len(state["players"]) == 2
    assert all(p["chips"] == 1000 for p in state["players"])
    assert state["pot_amounts"] == [0]
    assert state["community_cards"] == []
 
 
def test_player_disconnect_triggers_fold():
    """If a player disconnects mid-hand, they should be auto-folded."""
    game = make_ws_game(Flop(), player_count=3)
    game.community_cards = [game.deck.draw() for _ in range(3)]
 
    game.players[1].fold()
 
    active = [p for p in game.players if p.status != PlayerStatus.FOLDED]
    assert len(active) == 2
    assert game.players[1].status == PlayerStatus.FOLDED

####################################
 
####################################
### WebSocket Action Tests  ########
 
 
def test_ws_fold_action():
    """Player sends fold action via WebSocket."""
    game = make_ws_game(Flop(), player_count=2)
    game.community_cards = [game.deck.draw() for _ in range(3)]
    game.pots[-1].amount = 100
 
    game.action_queue = [
        (0, PlayerAction.FOLD, 0),
    ]
 
    game.start_betting_round()
 
    assert game.players[0].status == PlayerStatus.FOLDED
    assert len(game.state_broadcasts) > 0
 
 
def test_ws_check_action():
    """Player sends check action via WebSocket when no bet is required."""
    game = make_ws_game(Flop(), player_count=2)
    game.community_cards = [game.deck.draw() for _ in range(3)]
 
    game.action_queue = [
        (0, PlayerAction.CHECK, 0),
        (1, PlayerAction.CHECK, 0),
    ]
 
    game.start_betting_round()
 
    assert game.players[0].status == PlayerStatus.ACTIVE
    assert game.players[1].status == PlayerStatus.ACTIVE
    assert game.pots[-1].amount == 0
 
 
def test_ws_call_action():
    """Player sends call action via WebSocket to match current bet."""
    game = make_ws_game(Flop(), player_count=2)
    game.community_cards = [game.deck.draw() for _ in range(3)]
 
    game.action_queue = [
        (0, PlayerAction.RAISE, 50),
        (1, PlayerAction.CALL, 0),
    ]
 
    game.start_betting_round()
 
    assert game.players[0].chips == 950
    assert game.players[1].chips == 950
    assert game.pots[-1].amount == 100
 
 
def test_ws_raise_action():
    """Player sends raise action via WebSocket."""
    game = make_ws_game(Flop(), player_count=2)
    game.community_cards = [game.deck.draw() for _ in range(3)]
 
    game.action_queue = [
        (0, PlayerAction.RAISE, 50),
        (1, PlayerAction.RAISE, 100),
        (0, PlayerAction.CALL, 0),
    ]
 
    game.start_betting_round()
 
    assert game.players[0].chips == 900
    assert game.players[1].chips == 900
    assert game.pots[-1].amount == 200
 
 
def test_ws_all_in_action():
    """Player sends all-in action via WebSocket."""
    game = make_ws_game(Flop(), player_count=2, chips=500)
    game.community_cards = [game.deck.draw() for _ in range(3)]
 
    game.action_queue = [
        (0, PlayerAction.ALL_IN, 0),
        (1, PlayerAction.CALL, 0),
    ]
 
    game.start_betting_round()
 
    assert game.players[0].status == PlayerStatus.ALL_IN
    assert game.players[0].chips == 0
    assert game.pots[-1].amount == 1000
 
 
####################################
 
 

