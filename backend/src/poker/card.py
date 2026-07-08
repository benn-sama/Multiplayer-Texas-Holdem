from enum import Enum
from dataclasses import dataclass
from functools import total_ordering


class Rank(Enum):
    TWO = (2, "Two")
    THREE = (3, "Three")
    FOUR = (4, "Four")
    FIVE = (5, "Five")
    SIX = (6, "Six")
    SEVEN = (7, "Seven")
    EIGHT = (8, "Eight")
    NINE = (9, "Nine")
    TEN = (10, "Ten")
    JACK = (11, "Jack")
    QUEEN = (12, "Queen")
    KING = (13, "King")
    ACE = (14, "Ace")

    def __init__(self, value: int, display_name: str):
        self._value_ = value
        self.display_name = display_name


class Suit(Enum):
    CLUBS = "Clubs"
    DIAMONDS = "Diamonds"
    HEARTS = "Hearts"
    SPADES = "Spades"


@total_ordering
@dataclass(frozen=True)
class Card:
    rank: Rank
    suit: Suit

    def __str__(self) -> str:
        return f"{self.rank.display_name} of {self.suit.value}"

    def __lt__(self, other: "Card") -> bool:
        return self.rank.value < other.rank.value
