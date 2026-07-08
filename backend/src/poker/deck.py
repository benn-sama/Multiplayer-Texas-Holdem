from dataclasses import dataclass, field
from random import shuffle

from .card import Card, Rank, Suit


@dataclass
class Deck:
    cards: list[Card] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.cards:
            self._create_deck()
            self.shuffle()

    def _create_deck(self) -> None:
        self.cards = [Card(rank=rank, suit=suit) for suit in Suit for rank in Rank]

    def shuffle(self) -> None:
        shuffle(self.cards)

    def draw(self) -> Card:
        return self.cards.pop()

    def reset(self, shuffle: bool = True) -> None:
        self._create_deck()
        if shuffle:
            self.shuffle()
