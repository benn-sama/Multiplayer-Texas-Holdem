from pytest import raises
from poker.poker_player import PokerPlayer, PlayerStatus


def test_player_intalization():
    player = PokerPlayer(id=1, seat_position=1, chips=100)
    assert player.id == 1
    assert player.seat_position == 1
    assert player.chips == 100
    assert player.hole_cards == []
    assert player.status == PlayerStatus.ACTIVE
    assert player.current_bet == 0


def test_bet_normal():
    player = PokerPlayer(id=1, seat_position=1, chips=100)
    player.bet(30)
    assert player.chips == 70
    assert player.current_bet == 30
    assert player.status == PlayerStatus.ACTIVE


def test_bet_all_in():
    player = PokerPlayer(id=1, seat_position=1, chips=50)
    player.bet(50)
    assert player.chips == 0
    assert player.current_bet == 50
    assert player.status == PlayerStatus.ALL_IN


def test_cannot_bet_more_than_raised():
    player = PokerPlayer(id=1, seat_position=1, chips=40)
    with raises(ValueError) as excinfo:
        player.bet(50)

    assert "Not enough chips" in str(excinfo.value)
    assert player.chips == 40
    assert player.current_bet == 0
    assert player.status == PlayerStatus.ACTIVE


def test_fold():
    player = PokerPlayer(id=1, seat_position=1, chips=100)
    player.fold()
    assert player.status == PlayerStatus.FOLDED
