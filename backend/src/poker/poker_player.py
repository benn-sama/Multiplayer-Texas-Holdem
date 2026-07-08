from dataclasses import dataclass, field
from enum import Enum
from typing import List

from poker.card import Card


class PlayerStatus(Enum):
    ACTIVE = "active"
    FOLDED = "folded"
    ALL_IN = "all_in"


@dataclass
class PokerPlayer:
    id: int
    seat_position: int
    chips: int
    hole_cards: List[Card] = field(default_factory=list)
    status: PlayerStatus = PlayerStatus.ACTIVE
    current_bet: int = 0

    def bet(self, amount: int) -> None:
        if amount > self.chips:
            raise ValueError("Not enough chips")

        if self.status == PlayerStatus.FOLDED:
            raise NotImplementedError

        self.chips -= amount
        self.current_bet += amount

        if self.chips == 0:
            self.status = PlayerStatus.ALL_IN

    def fold(self) -> None:
        self.status = PlayerStatus.FOLDED

    def reset_for_new_hand(self) -> None:
        self.hole_cards.clear()
        self.current_bet = 0
        self.status = PlayerStatus.ACTIVE
