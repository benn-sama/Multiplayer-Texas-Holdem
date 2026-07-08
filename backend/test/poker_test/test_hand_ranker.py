from poker.card import Card, Rank, Suit
from pytest import mark

from poker.hand_ranker import (
    HandRanks,
    evaluate_hand,
    get_best_hand,
)

ROYAL_FLUSH = [
    Card(rank=Rank.TEN, suit=Suit.HEARTS),
    Card(rank=Rank.JACK, suit=Suit.HEARTS),
    Card(rank=Rank.QUEEN, suit=Suit.HEARTS),
    Card(rank=Rank.KING, suit=Suit.HEARTS),
    Card(rank=Rank.ACE, suit=Suit.HEARTS),
]

STRAIGHT_FLUSH = [
    Card(rank=Rank.NINE, suit=Suit.HEARTS),
    Card(rank=Rank.TEN, suit=Suit.HEARTS),
    Card(rank=Rank.JACK, suit=Suit.HEARTS),
    Card(rank=Rank.QUEEN, suit=Suit.HEARTS),
    Card(rank=Rank.KING, suit=Suit.HEARTS),
]

FOUR_OF_A_KIND = [
    Card(rank=Rank.ACE, suit=Suit.CLUBS),
    Card(rank=Rank.ACE, suit=Suit.HEARTS),
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.ACE, suit=Suit.DIAMONDS),
    Card(rank=Rank.TEN, suit=Suit.DIAMONDS),
]

FULL_HOUSE = [
    Card(rank=Rank.ACE, suit=Suit.CLUBS),
    Card(rank=Rank.ACE, suit=Suit.DIAMONDS),
    Card(rank=Rank.ACE, suit=Suit.HEARTS),
    Card(rank=Rank.TEN, suit=Suit.SPADES),
    Card(rank=Rank.TEN, suit=Suit.CLUBS),
]

FLUSH = [
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.SIX, suit=Suit.SPADES),
    Card(rank=Rank.TWO, suit=Suit.SPADES),
    Card(rank=Rank.SEVEN, suit=Suit.SPADES),
    Card(rank=Rank.THREE, suit=Suit.SPADES),
]

STRAIGHT = [
    Card(rank=Rank.FIVE, suit=Suit.SPADES),
    Card(rank=Rank.SIX, suit=Suit.CLUBS),
    Card(rank=Rank.SEVEN, suit=Suit.SPADES),
    Card(rank=Rank.EIGHT, suit=Suit.HEARTS),
    Card(rank=Rank.NINE, suit=Suit.DIAMONDS),
]

LOW_STRAIGHT = [
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.TWO, suit=Suit.CLUBS),
    Card(rank=Rank.THREE, suit=Suit.SPADES),
    Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    Card(rank=Rank.FIVE, suit=Suit.DIAMONDS),
]

HIGH_STRAIGHT = [
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.KING, suit=Suit.CLUBS),
    Card(rank=Rank.QUEEN, suit=Suit.SPADES),
    Card(rank=Rank.JACK, suit=Suit.HEARTS),
    Card(rank=Rank.TEN, suit=Suit.DIAMONDS),
]

THREE_OF_A_KIND = [
    Card(rank=Rank.ACE, suit=Suit.CLUBS),
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.ACE, suit=Suit.HEARTS),
    Card(rank=Rank.FOUR, suit=Suit.HEARTS),
    Card(rank=Rank.FIVE, suit=Suit.DIAMONDS),
]

TWO_PAIR = [
    Card(rank=Rank.ACE, suit=Suit.CLUBS),
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.KING, suit=Suit.CLUBS),
    Card(rank=Rank.KING, suit=Suit.SPADES),
    Card(rank=Rank.SIX, suit=Suit.CLUBS),
]

ONE_PAIR = [
    Card(rank=Rank.ACE, suit=Suit.CLUBS),
    Card(rank=Rank.ACE, suit=Suit.SPADES),
    Card(rank=Rank.KING, suit=Suit.CLUBS),
    Card(rank=Rank.QUEEN, suit=Suit.SPADES),
    Card(rank=Rank.SIX, suit=Suit.CLUBS),
]

HIGH_CARD = [
    Card(rank=Rank.ACE, suit=Suit.CLUBS),
    Card(rank=Rank.TWO, suit=Suit.SPADES),
    Card(rank=Rank.KING, suit=Suit.CLUBS),
    Card(rank=Rank.QUEEN, suit=Suit.SPADES),
    Card(rank=Rank.SIX, suit=Suit.CLUBS),
]


@mark.parametrize(
    "hand, expected_rank",
    [
        (ROYAL_FLUSH, HandRanks.ROYAL_FLUSH),
        (STRAIGHT_FLUSH, HandRanks.STRAIGHT_FLUSH),
        (FOUR_OF_A_KIND, HandRanks.FOUR_OF_A_KIND),
        (FLUSH, HandRanks.FLUSH),
        (STRAIGHT, HandRanks.STRAIGHT),
        (LOW_STRAIGHT, HandRanks.STRAIGHT),
        (HIGH_STRAIGHT, HandRanks.STRAIGHT),
        (THREE_OF_A_KIND, HandRanks.THREE_OF_A_KIND),
        (TWO_PAIR, HandRanks.TWO_PAIR),
        (ONE_PAIR, HandRanks.ONE_PAIR),
        (HIGH_CARD, HandRanks.HIGH_CARD),
    ],
)
def test_evaluate_hand_rank(hand: list[Card], expected_rank: HandRanks):
    result = evaluate_hand(hand)
    assert result.rank == expected_rank


def test_get_best_hand():
    hand = [
        *ROYAL_FLUSH,
        Card(rank=Rank.TWO, suit=Suit.CLUBS),
        Card(rank=Rank.TWO, suit=Suit.DIAMONDS),
    ]

    best = get_best_hand(hand)

    assert best.rank == HandRanks.ROYAL_FLUSH
    assert set(best.cards) == set(ROYAL_FLUSH)


def test_get_hand_rank_beats_tiebreakers():
    hand = [
        *FLUSH,
        Card(rank=Rank.ACE, suit=Suit.HEARTS),
        Card(rank=Rank.ACE, suit=Suit.DIAMONDS),
    ]

    best = get_best_hand(hand)

    assert best.rank == HandRanks.FLUSH


def test_hand_result_comparisons():
    flush = get_best_hand(
        [
            *FLUSH,
            Card(rank=Rank.TWO, suit=Suit.CLUBS),
            Card(rank=Rank.TWO, suit=Suit.HEARTS),
        ]
    )

    high_card = get_best_hand(
        [
            *HIGH_CARD,
            Card(rank=Rank.THREE, suit=Suit.DIAMONDS),
            Card(rank=Rank.FOUR, suit=Suit.HEARTS),
        ]
    )

    assert flush != high_card
    assert flush > high_card


def test_hand_result_str():
    hand = evaluate_hand(ROYAL_FLUSH)
    result_str = str(hand)

    assert "ROYAL_FLUSH" in result_str

    for card in ROYAL_FLUSH:
        assert str(card) in result_str
