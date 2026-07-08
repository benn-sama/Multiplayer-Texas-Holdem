from pytest import raises
from poker.card import Card, Rank, Suit
from poker.deck import Deck
from random import seed


def test_deck_intalization():
    deck = Deck()
    suits_in_deck = {card.suit for card in deck.cards}
    ranks_in_deck = {card.rank for card in deck.cards}

    assert len(deck.cards) == 52
    assert len(set(deck.cards)) == 52
    assert suits_in_deck == set(Suit)
    assert ranks_in_deck == set(Rank)


def test_deck_shuffle():
    deck = Deck()
    original_cards = deck.cards.copy()

    seed(23)
    deck.shuffle()

    assert set(deck.cards) == set(original_cards)
    assert deck.cards != original_cards


def test_deck_draw():
    deck = Deck()
    card_drawn = deck.draw()

    assert isinstance(card_drawn, Card)
    assert len(deck.cards) == 51
    assert card_drawn not in deck.cards


def test_draw_empty_deck():
    deck = Deck()
    deck.cards.clear()

    with raises(IndexError):
        deck.draw()


def test_deck_reset():
    deck = Deck()
    deck.draw()
    deck.draw()
    deck.reset()
    suits_in_deck = {card.suit for card in deck.cards}
    ranks_in_deck = {card.rank for card in deck.cards}

    assert len(deck.cards) == 52
    assert suits_in_deck == set(Suit)
    assert ranks_in_deck == set(Rank)
