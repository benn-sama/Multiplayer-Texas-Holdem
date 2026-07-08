import pytest
from pydantic import ValidationError

from poker.schemas import JoinMessage, NewHandMessage, PlayerActionMessage


def test_join_valid():
    msg = JoinMessage.model_validate({"id": 1, "username": "Alice"})
    assert msg.id == 1
    assert msg.username == "Alice"


def test_join_missing_id():
    with pytest.raises(ValidationError):
        JoinMessage.model_validate({"username": "Alice"})


def test_join_missing_username():
    with pytest.raises(ValidationError):
        JoinMessage.model_validate({"id": 1})


def test_join_id_not_int():
    with pytest.raises(ValidationError):
        JoinMessage.model_validate({"id": "not_an_int", "username": "Alice"})


def test_join_username_empty():
    with pytest.raises(ValidationError):
        JoinMessage.model_validate({"id": 1, "username": ""})


def test_join_username_too_long():
    with pytest.raises(ValidationError):
        JoinMessage.model_validate({"id": 1, "username": "a" * 33})


def test_join_username_max_length():
    msg = JoinMessage.model_validate({"id": 1, "username": "a" * 32})
    assert len(msg.username) == 32


def test_action_valid_call():
    msg = PlayerActionMessage.model_validate(
        {"room_id": "room-1", "player_id": 1, "action": "call", "amount": 0}
    )
    assert msg.room_id == "room-1"
    assert msg.player_id == 1
    assert msg.amount == 0


def test_action_valid_raise():
    msg = PlayerActionMessage.model_validate(
        {"room_id": "room-1", "player_id": 1, "action": "raise", "amount": 50}
    )
    assert msg.amount == 50


def test_action_amount_defaults_to_zero():
    msg = PlayerActionMessage.model_validate(
        {"room_id": "room-1", "player_id": 1, "action": "fold"}
    )
    assert msg.amount == 0


def test_action_negative_amount_rejected():
    with pytest.raises(ValidationError):
        PlayerActionMessage.model_validate(
            {"room_id": "room-1", "player_id": 1, "action": "raise", "amount": -10}
        )


def test_action_invalid_action_string():
    with pytest.raises(ValidationError):
        PlayerActionMessage.model_validate(
            {"room_id": "room-1", "player_id": 1, "action": "steal", "amount": 0}
        )


def test_action_missing_room_id():
    with pytest.raises(ValidationError):
        PlayerActionMessage.model_validate({"player_id": 1, "action": "call"})


def test_action_missing_player_id():
    with pytest.raises(ValidationError):
        PlayerActionMessage.model_validate({"room_id": "room-1", "action": "call"})


def test_action_player_id_not_int():
    with pytest.raises(ValidationError):
        PlayerActionMessage.model_validate(
            {"room_id": "room-1", "player_id": "one", "action": "call"}
        )


def test_new_hand_valid():
    msg = NewHandMessage.model_validate({"room_id": "room-1"})
    assert msg.room_id == "room-1"


def test_new_hand_missing_room_id():
    with pytest.raises(ValidationError):
        NewHandMessage.model_validate({})
