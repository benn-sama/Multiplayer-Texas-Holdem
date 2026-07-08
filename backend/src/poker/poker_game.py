from __future__ import annotations
from abc import ABC, abstractmethod


from .poker_player import PokerPlayer
from .poker_player import PlayerStatus
from .card import Card
from .deck import Deck
from .pot import Pot


class PokerGame:
    def __init__(
        self,
        phase: PokerPhase,
        players: list[PokerPlayer],
        small_blind: int = 1,
        big_blind: int = 2,
    ) -> None:
        self.players: list[PokerPlayer] = players
        self.pots: list[Pot] = [Pot()]
        self.community_cards: list[Card] = []
        self.current_bet = 0
        self.small_blind: int = small_blind
        self.big_blind: int = big_blind
        self.dealer_index = 0
        self.deck: Deck
        self.transition_to(phase)

    def start_betting_round(self, starting_player_index: int = 0) -> None:
        from .betting import BettingRound

        BettingRound(self, starting_player_index).run()

    # Check at the start of each turn if each player has folded or not.
    def check_for_winner(self) -> bool:
        active = [p for p in self.players if p.status != PlayerStatus.FOLDED]
        if len(active) == 1:
            for pot in self.pots:
                active[0].chips += pot.amount
                pot.amount = 0
            return True
        return False

    def transition_to(self, phase: PokerPhase):
        self._phase: PokerPhase = phase
        self._phase.poker_game = self


class PokerPhase(ABC):
    @property
    def poker_game(self) -> PokerGame:
        return self._poker_game

    @poker_game.setter
    def poker_game(self, poker_game: PokerGame) -> None:
        self._poker_game: PokerGame = poker_game

    @abstractmethod
    def start(self) -> None:
        pass
