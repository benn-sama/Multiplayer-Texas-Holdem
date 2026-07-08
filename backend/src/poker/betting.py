from enum import Enum

from .pot import Pot
from .poker_player import PokerPlayer, PlayerStatus
from .poker_game import PokerGame


class PlayerAction(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    RAISE = "raise"
    ALL_IN = "all in"


class BettingRound:
    def __init__(self, game: PokerGame, starting_player_index: int = 0) -> None:
        self.game: PokerGame = game
        self.starting_player_index: int = starting_player_index

    def run(self):
        needs_to_act: set[int] = self._players_needing_action()
        index: int = self.starting_player_index
        num: int = len(self.game.players)

        while needs_to_act:
            player: PokerPlayer = self.game.players[index % num]
            index += 1

            if player.id not in needs_to_act:
                continue

            needs_to_act.discard(player.id)

            action: PlayerAction
            amount: int

            action, amount = self._get_player_action(player)
            self._apply_action(player, action, amount, needs_to_act)

            if self._hand_is_over():
                break

        self._collect_bets()

    def _get_player_action(self, player: PokerPlayer) -> tuple[PlayerAction, int]:
        raise NotImplementedError("Connect this to the WebSockets and the ")

    def _apply_action(
        self,
        player: PokerPlayer,
        action: PlayerAction,
        amount: int,
        needs_to_act: set[int],
    ) -> None:
        match action:
            case PlayerAction.FOLD:
                player.fold()
            case PlayerAction.CHECK:
                if self.game.current_bet != player.current_bet:
                    raise ValueError("Player cannot check at this time")
            case PlayerAction.CALL:
                call_amount: int = max(0, self.game.current_bet - player.current_bet)
                player.bet(min(call_amount, player.chips))
            case PlayerAction.RAISE:
                self._handle_raise(player, amount, needs_to_act)
            case PlayerAction.ALL_IN:
                self._handle_all_in(player, needs_to_act)

    def _handle_raise(
        self,
        player: PokerPlayer,
        amount: int,
        needs_to_act: set[int],
    ) -> None:
        if amount <= self.game.current_bet:
            raise ValueError(
                f"Raise amount {amount} must exceed current bet {self.game.current_bet}"
            )

        increment: int = amount - player.current_bet
        player.bet(increment)
        self.game.current_bet = amount

        self._reopen_actions(except_player=player, needs_to_act=needs_to_act)

    def _handle_all_in(
        self,
        player: PokerPlayer,
        needs_to_act: set[int],
    ) -> None:
        player.bet(player.chips)
        total: int = player.current_bet

        if total > self.game.current_bet:
            self.game.current_bet = total
            self._reopen_actions(except_player=player, needs_to_act=needs_to_act)

    @property
    def _active_players(self) -> list[PokerPlayer]:
        return [p for p in self.game.players if p.status == PlayerStatus.ACTIVE]

    def _reopen_actions(
        self,
        except_player: PokerPlayer,
        needs_to_act: set[int],
    ) -> None:
        for p in self._active_players:
            if p.id != except_player.id and p.chips > 0:
                needs_to_act.add(p.id)

    def _players_needing_action(self) -> set[int]:
        return {p.id for p in self._active_players}

    def _hand_is_over(self) -> bool:
        non_folded = [p for p in self.game.players if p.status != PlayerStatus.FOLDED]
        return len(non_folded) <= 1
    
    def _collect_bets(self) -> None:
        players: list[PokerPlayer] = [p for p in self.game.players if p.current_bet > 0]
        first_pot: bool = True

        while players:
            min_bet: int = min(p.current_bet for p in players)

            if first_pot:
                pot: Pot = self.game.pots[-1]
                first_pot = False
            else:
                pot = Pot()
                self.game.pots.append(pot)

            pot.amount += min_bet * len(players)
            pot.eligible_players = {p.id for p in players}

            for p in players:
                p.current_bet -= min_bet

            players = [p for p in players if p.current_bet > 0]

        self.game.current_bet = 0
