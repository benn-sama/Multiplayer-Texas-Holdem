from poker.card import Card, Rank, Suit


def test_str_representation():
    card = Card(rank=Rank.ACE, suit=Suit.SPADES)
    assert str(card) == "Ace of Spades"


def test_comparison():
    ace = Card(rank=Rank.ACE, suit=Suit.SPADES)
    king = Card(rank=Rank.KING, suit=Suit.HEARTS)
    two = Card(rank=Rank.TWO, suit=Suit.CLUBS)

    assert two < king < ace
    assert ace > king > two


def test_equality():
    card1 = Card(rank=Rank.ACE, suit=Suit.SPADES)
    card2 = Card(rank=Rank.ACE, suit=Suit.SPADES)
    card3 = Card(rank=Rank.ACE, suit=Suit.HEARTS)

    assert card1 == card2
    assert card1 != card3
