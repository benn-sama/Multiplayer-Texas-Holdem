from collections import Counter
from enum import Enum
from itertools import combinations
from typing import Sequence
from functools import total_ordering


from .card import Card


class HandRanks(Enum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8
    ROYAL_FLUSH = 9


@total_ordering
class HandResult:
    def __init__(
        self, rank: HandRanks, cards: tuple[Card, ...], tiebreakers: tuple[int, ...]
    ):
        self.rank = rank
        self.cards = cards
        self.tiebreakers = tiebreakers

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, HandResult):
            return NotImplemented
        return self.rank == other.rank and self.tiebreakers == other.tiebreakers

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, HandResult):
            return NotImplemented
        return (
            self.rank.value,
            self.tiebreakers,
        ) < (
            other.rank.value,
            other.tiebreakers,
        )

    def __str__(self) -> str:
        cards_str = ", ".join(str(card) for card in self.cards)
        return f"{self.rank.name}: {cards_str}"


def get_best_hand(hand: list[Card]) -> HandResult:
    if len(hand) != 7:
        raise ValueError("Expected 7 cards")

    return max(
        (evaluate_hand(combo) for combo in combinations(hand, 5)),
        key=lambda r: (r.rank.value, r.tiebreakers),
    )


def evaluate_hand(hand: Sequence[Card]):
    if len(hand) != 5:
        raise ValueError("Expected 5 cards")

    ranks = [card.rank.value for card in hand]
    suits = [card.suit for card in hand]

    rank_counts = Counter(ranks)
    counts = sorted(rank_counts.values(), reverse=True)

    is_flush = len(set(suits)) == 1
    is_straight, straight_high = check_straight(ranks)

    #Updated this to fix ties:
    tiebreakers = tuple(
        rank for rank, _ in sorted(
            rank_counts.items(),
            key=lambda x: (x[1], x[0]),
            reverse=True
        )
    )
    
    cards_tuple = tuple(sorted(hand, reverse=True))

    if is_straight and is_flush:
        rank_type = (
            HandRanks.ROYAL_FLUSH if straight_high == 14 else HandRanks.STRAIGHT_FLUSH
        )
        return HandResult(rank_type, cards_tuple, (straight_high,))

    if counts == [4, 1]:
        return HandResult(HandRanks.FOUR_OF_A_KIND, cards_tuple, tiebreakers)

    if counts == [3, 2]:
        return HandResult(HandRanks.FULL_HOUSE, cards_tuple, tiebreakers)

    if is_flush:
        return HandResult(HandRanks.FLUSH, cards_tuple, tiebreakers)

    if is_straight:
        return HandResult(HandRanks.STRAIGHT, cards_tuple, tiebreakers)

    if counts == [3, 1, 1]:
        return HandResult(HandRanks.THREE_OF_A_KIND, cards_tuple, tiebreakers)

    if counts == [2, 2, 1]:
        return HandResult(HandRanks.TWO_PAIR, cards_tuple, tiebreakers)

    if counts == [2, 1, 1, 1]:
        return HandResult(HandRanks.ONE_PAIR, cards_tuple, tiebreakers)

    return HandResult(HandRanks.HIGH_CARD, cards_tuple, tiebreakers)


def check_straight(ranks: list[int]) -> tuple[bool, int]:
    sorted_ranks = sorted(ranks, reverse=True)

    if sorted_ranks == list(range(sorted_ranks[0], sorted_ranks[0] - 5, -1)):
        return True, sorted_ranks[0]

    if sorted(ranks) == [2, 3, 4, 5, 14]:
        return True, 5

    return False, 0
