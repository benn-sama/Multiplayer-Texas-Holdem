from typing import Sequence, Tuple
from poker.betting import BettingRound, PlayerAction
from poker.poker_player import PlayerStatus, PokerPlayer
from poker.poker_game import PokerGame
from poker.phases import PreFlop


class MockBettingRound(BettingRound):
    def __init__(
        self,
        game: PokerGame,
        actions: Sequence[Tuple[PlayerAction, int]],
        starting_player_index: int = 0,
    ) -> None:
        super().__init__(game, starting_player_index)
        self._mock_actions: Sequence[Tuple[PlayerAction, int]] = actions
        self.index = 0

    def _get_player_action(self, player: PokerPlayer) -> tuple[PlayerAction, int]:
        action: Tuple[PlayerAction, int] = self._mock_actions[self.index]
        self.index += 1
        return action


def test_raise_call() -> None:
    p0 = PokerPlayer(0, 0, 1000, [])
    p1 = PokerPlayer(1, 1, 1000, [])
    game = PokerGame(PreFlop(), [p0, p1])

    actions: list[tuple[PlayerAction, int]] = [
        (PlayerAction.RAISE, 50),
        (PlayerAction.CALL, 0),
    ]

    round = MockBettingRound(game, actions)
    round.run()

    assert game.pots[-1].amount == 100
    assert p0.chips == 950
    assert p1.chips == 950


def test_fold_ends_hand() -> None:
    p0 = PokerPlayer(0, 0, 1000, [])
    p1 = PokerPlayer(1, 1, 1000, [])
    game = PokerGame(PreFlop(), [p0, p1])

    actions: list[tuple[PlayerAction, int]] = [
        (PlayerAction.RAISE, 50),
        (PlayerAction.FOLD, 0),
    ]

    round = MockBettingRound(game, actions)
    round.run()

    assert p1.status == PlayerStatus.FOLDED
    assert game.pots[-1].amount == 50


def test_all_in_and_side_pots() -> None:
    p0 = PokerPlayer(0, 0, 50, [])
    p1 = PokerPlayer(1, 1, 100, [])
    p2 = PokerPlayer(2, 2, 200, [])
    game = PokerGame(PreFlop(), [p0, p1, p2])

    actions: list[tuple[PlayerAction, int]] = [
        (PlayerAction.ALL_IN, 0),
        (PlayerAction.CALL, 0),
        (PlayerAction.RAISE, 100),
        (PlayerAction.ALL_IN, 0),
    ]

    round = MockBettingRound(game, actions)
    round.run()

    pot_amounts: list[int] = [pot.amount for pot in game.pots]
    eligible_counts: list[int] = [len(pot.eligible_players) for pot in game.pots]

    assert pot_amounts == [150, 100]
    assert eligible_counts == [3, 2]

    assert p0.chips == 0
    assert p1.chips == 0
    assert p2.chips == 100


def test_all_in_below_current_bet() -> None:
    p0 = PokerPlayer(0, 0, 200, [])
    p1 = PokerPlayer(1, 1, 50, [])
    game = PokerGame(PreFlop(), [p0, p1])

    actions: list[tuple[PlayerAction, int]] = [
        (PlayerAction.RAISE, 100),
        (PlayerAction.ALL_IN, 0),
    ]

    round = MockBettingRound(game, actions)
    round.run()

    pot_amounts: list[int] = [pot.amount for pot in game.pots]
    eligible_count: list[int] = [len(pot.eligible_players) for pot in game.pots]

    assert pot_amounts == [100, 50]
    assert eligible_count == [2, 1]
    assert p0.chips == 100
    assert p1.chips == 0


def test_raise_reopens_action() -> None:
    p0 = PokerPlayer(0, 0, 1000, [])
    p1 = PokerPlayer(1, 1, 1000, [])
    game = PokerGame(PreFlop(), [p0, p1])

    actions: list[tuple[PlayerAction, int]] = [
        (PlayerAction.RAISE, 50),
        (PlayerAction.RAISE, 100),
        (PlayerAction.CALL, 0),
    ]

    round = MockBettingRound(game, actions)
    round.run()

    assert game.pots[-1].amount == 200
    assert p0.chips == 900
    assert p1.chips == 900
