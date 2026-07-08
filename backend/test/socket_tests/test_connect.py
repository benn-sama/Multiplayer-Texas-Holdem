import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from serverconn import server
from serverconn.events.connect import (
    _action_timers,
    _cancel_timer,
    _deal_hole_cards,
    _prompt_next_turn,
    action,
    join,
    new_hand,
    disconnect,
    _broadcast_state,
    matchmaking,
)
from poker.game_manager import GameManager


# Fixtures
@pytest.fixture(autouse=True)
def clean_server_state():
    server.rooms.clear()
    server.room_ids.clear()
    matchmaking.queue.clear()
    _action_timers.clear()
    yield
    server.rooms.clear()
    server.room_ids.clear()
    matchmaking.queue.clear()
    _action_timers.clear()


@pytest.fixture
def mock_sio():
    mock = AsyncMock()
    mock.emit = AsyncMock()
    mock.enter_room = AsyncMock()
    mock.get_session = AsyncMock(return_value=None)
    with patch("serverconn.events.connect.sio", mock):
        yield mock


@pytest.fixture
def room_with_three_players(mock_sio):
    gm = GameManager()
    gm.add_player(1, "Alice")
    gm.add_player(2, "Bob")
    gm.add_player(3, "Charlie")
    room_id = "test_room"
    room = {
        "game_state": gm,
        "players": [
            {"sid": "sid_alice", "player_id": 1, "username": "Alice"},
            {"sid": "sid_bob", "player_id": 2, "username": "Bob"},
            {"sid": "sid_charlie", "player_id": 3, "username": "Charlie"},
        ],
        "new_hand_votes": set(),
    }
    server.rooms[room_id] = room
    return room_id, room, gm


@pytest.fixture
def room_with_hand_started(room_with_three_players):
    room_id, room, gm = room_with_three_players
    state = gm.start_hand()
    return room_id, room, gm, state


def find_emits(mock_sio, event_name):
    return [call for call in mock_sio.emit.call_args_list if call.args[0] == event_name]


# Join Tests
@pytest.mark.asyncio
async def test_first_player_enters_queue(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    assert len(server.rooms) == 0
    assert matchmaking.is_queued(1)
    assert matchmaking.size() == 1


@pytest.mark.asyncio
async def test_second_player_stays_in_queue(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    await join("sid2", {"id": 2, "username": "Bob"})
    assert len(server.rooms) == 0
    assert matchmaking.size() == 2


@pytest.mark.asyncio
async def test_three_players_create_room_and_start_hand(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    await join("sid2", {"id": 2, "username": "Bob"})
    assert len(server.rooms) == 0

    await join("sid3", {"id": 3, "username": "Charlie"})
    assert len(server.rooms) == 1
    assert matchmaking.size() == 0

    room_id = list(server.rooms.keys())[0]
    assert server.rooms[room_id]["game_state"].hand_in_progress is True


@pytest.mark.asyncio
async def test_duplicate_player_id_emits_error(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    await join("sid2", {"id": 1, "username": "AliceDuplicate"})

    mock_sio.emit.assert_any_call(
        "room_join_failed",
        {"error": "Player with id 1 already exists"},
        room="sid2",
    )


@pytest.mark.asyncio
async def test_hand_start_emits_game_state_and_hole_cards(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    await join("sid2", {"id": 2, "username": "Bob"})
    await join("sid3", {"id": 3, "username": "Charlie"})

    assert len(find_emits(mock_sio, "game_state")) >= 1
    assert len(find_emits(mock_sio, "hole_cards")) == 3


@pytest.mark.asyncio
async def test_room_joined_emitted_to_all_three_players(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    await join("sid2", {"id": 2, "username": "Bob"})
    await join("sid3", {"id": 3, "username": "Charlie"})

    calls = find_emits(mock_sio, "room_joined")
    assert len(calls) == 3
    sids = {call.kwargs["room"] for call in calls}
    assert "sid1" in sids
    assert "sid2" in sids
    assert "sid3" in sids


# Action Tests


@pytest.mark.asyncio
async def test_valid_call_broadcasts_state(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started
    current_turn = gm.get_current_turn()
    assert current_turn is not None

    await action(
        "sid_actor",
        {"room_id": room_id, "action": "call", "player_id": current_turn, "amount": 0},
    )

    assert len(find_emits(mock_sio, "game_state")) >= 1


@pytest.mark.asyncio
async def test_wrong_player_emits_error(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    wrong_player = 1 if current_turn == 2 else 2

    await action(
        "sid_wrong",
        {
            "room_id": room_id,
            "action": "call",
            "player_id": wrong_player,
            "amount": 0,
        },
    )

    mock_sio.emit.assert_any_call(
        "error",
        {"message": "Not your turn"},
        room="sid_wrong",
    )


@pytest.mark.asyncio
async def test_invalid_room_emits_error(mock_sio):
    await action(
        "sid1",
        {"room_id": "nonexistent", "action": "call", "player_id": 1},
    )

    mock_sio.emit.assert_any_call(
        "error",
        {"message": "Room not found"},
        room="sid1",
    )


@pytest.mark.asyncio
async def test_fold_ends_hand(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started
    current_turn = gm.get_current_turn()
    await action(
        "sid_actor",
        {"room_id": room_id, "action": "fold", "player_id": current_turn, "amount": 0},
    )

    assert gm.hand_in_progress is True

    current_turn = gm.get_current_turn()
    await action(
        "sid_actor",
        {"room_id": room_id, "action": "fold", "player_id": current_turn, "amount": 0},
    )
    assert gm.hand_in_progress is False


@pytest.mark.asyncio
async def test_raise_no_error(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    await action(
        "sid_actor",
        {
            "room_id": room_id,
            "action": "raise",
            "player_id": current_turn,
            "amount": 50,
        },
    )

    assert len(find_emits(mock_sio, "error")) == 0


@pytest.mark.asyncio
async def test_invalid_action_string_emits_error(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    await action(
        "sid_actor",
        {
            "room_id": room_id,
            "action": "invalid_action",
            "player_id": current_turn,
            "amount": 0,
        },
    )

    assert len(find_emits(mock_sio, "error")) >= 1


@pytest.mark.asyncio
async def test_check_when_bet_exists_emits_error(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    await action(
        "sid_actor",
        {
            "room_id": room_id,
            "action": "raise",
            "player_id": current_turn,
            "amount": 50,
        },
    )

    next_turn = gm.get_current_turn()
    await action(
        "sid_actor",
        {
            "room_id": room_id,
            "action": "check",
            "player_id": next_turn,
            "amount": 0,
        },
    )

    assert len(find_emits(mock_sio, "error")) >= 1


# New Hand Tests


@pytest.mark.asyncio
async def test_new_hand_resets_and_broadcasts(mock_sio, room_with_three_players):
    room_id, _, gm = room_with_three_players

    gm.start_hand()
    current = gm.get_current_turn()
    gm.submit_action(current, "fold")
    current = gm.get_current_turn()
    gm.submit_action(current, "fold")
    assert gm.hand_in_progress is False

    mock_sio.emit.reset_mock()

    await new_hand("sid_alice", {"room_id": room_id})
    await new_hand("sid_bob", {"room_id": room_id})
    await new_hand("sid_charlie", {"room_id": room_id})

    assert len(find_emits(mock_sio, "game_state")) >= 1
    assert gm.hand_in_progress is True


@pytest.mark.asyncio
async def test_nonexistent_room_new_hand_emits_error(mock_sio):
    await new_hand("sid1", {"room_id": "nonexistent"})

    mock_sio.emit.assert_any_call(
        "error",
        {"message": "Room not found"},
        room="sid1",
    )


# Disconnect Tests


@pytest.mark.asyncio
async def test_removes_from_room(mock_sio, room_with_hand_started):
    room_id, room, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    entry = next(e for e in room["players"] if e["player_id"] == current_turn)

    await disconnect(entry["sid"])

    sids = [e["sid"] for e in room["players"]]
    assert entry["sid"] not in sids


@pytest.mark.asyncio
async def test_unknown_sid_is_noop(mock_sio, room_with_hand_started):
    await disconnect("unknown_sid")


@pytest.mark.asyncio
async def test_last_player_cleans_up_room(mock_sio):
    await join("sid1", {"id": 1, "username": "Alice"})
    await join("sid2", {"id": 2, "username": "Bob"})
    await join("sid3", {"id": 3, "username": "Charlie"})
    room_id = list(server.rooms.keys())[0]

    await disconnect("sid1")
    await disconnect("sid2")
    await disconnect("sid3")
    assert room_id not in server.rooms


@pytest.mark.asyncio
async def test_broadcasts_updated_state(mock_sio, room_with_hand_started):
    room_id, room, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    entry = next(e for e in room["players"] if e["player_id"] == current_turn)

    mock_sio.emit.reset_mock()
    await disconnect(entry["sid"])

    assert len(find_emits(mock_sio, "game_state")) >= 1


@pytest.mark.asyncio
async def test_non_current_player_disconnect(mock_sio, room_with_hand_started):
    room_id, room, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    other_id = 1 if current_turn == 2 else 2
    entry = next(e for e in room["players"] if e["player_id"] == other_id)

    await disconnect(entry["sid"])

    sids = [e["sid"] for e in room["players"]]
    assert entry["sid"] not in sids


# Broadcast State Tests


@pytest.mark.asyncio
async def test_emits_game_state_to_room(mock_sio):
    state = {"type": "test", "data": 42}
    await _broadcast_state("room-1", state)

    mock_sio.emit.assert_called_once_with(
        "game_state",
        {"game_state": state},
        room="room-1",
    )


# Cancel Timer Tests


def test_cancel_existing_timer():
    mock_timer = MagicMock()
    mock_timer.done.return_value = False
    _action_timers["room-1"] = mock_timer

    _cancel_timer("room-1")

    mock_timer.cancel.assert_called_once()
    assert "room-1" not in _action_timers


def test_nonexistent_timer_is_noop():
    _cancel_timer("nonexistent_room")
    assert "nonexistent_room" not in _action_timers


def test_done_timer_not_cancelled():
    mock_timer = MagicMock()
    mock_timer.done.return_value = True
    _action_timers["room-1"] = mock_timer

    _cancel_timer("room-1")

    mock_timer.cancel.assert_not_called()
    assert "room-1" not in _action_timers


# Deal Hole Cards Tests


@pytest.mark.asyncio
async def test_sends_cards_to_each_player(mock_sio, room_with_hand_started):
    room_id, _, _, _ = room_with_hand_started

    mock_sio.reset_mock()
    await _deal_hole_cards(room_id)

    calls = find_emits(mock_sio, "hole_cards")
    assert len(calls) == 3

    targeted_sids = {call.kwargs["room"] for call in calls}
    assert "sid_alice" in targeted_sids
    assert "sid_bob" in targeted_sids
    assert "sid_charlie" in targeted_sids


@pytest.mark.asyncio
async def test_nonexistent_room_is_noop(mock_sio):
    await _deal_hole_cards("nonexistent_room")
    mock_sio.emit.assert_not_called()
    assert len(find_emits(mock_sio, "hole_cards")) == 0


# Prompt Next Turn Tests


@pytest.mark.asyncio
async def test_emits_your_turn(mock_sio, room_with_hand_started):
    room_id, _, _, state = room_with_hand_started

    mock_sio.reset_mock()
    await _prompt_next_turn(room_id, state)

    calls = find_emits(mock_sio, "your_turn")
    assert len(calls) == 1

    turn_data = calls[0][0][1]
    assert "player_id" in turn_data
    assert "timeout_seconds" in turn_data


@pytest.mark.asyncio
async def test_hand_over_no_your_turn(mock_sio, room_with_hand_started):
    room_id, _, _, _ = room_with_hand_started

    mock_sio.reset_mock()
    await _prompt_next_turn(room_id, {"type": "hand_over", "current_turn": None})
    assert len(find_emits(mock_sio, "your_turn")) == 0


@pytest.mark.asyncio
async def test_game_over_no_your_turn(mock_sio, room_with_hand_started):
    room_id, _, _, _ = room_with_hand_started

    mock_sio.reset_mock()
    await _prompt_next_turn(room_id, {"type": "game_over"})
    assert len(find_emits(mock_sio, "your_turn")) == 0


# Full Hand Flow Test


@pytest.mark.asyncio
async def test_call_then_check_advances_past_preflop(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    assert current_turn is not None

    await action(
        "sid1",
        {"room_id": room_id, "action": "call", "player_id": current_turn, "amount": 0},
    )

    next_turn = gm.get_current_turn()
    await action(
        "sid2",
        {
            "room_id": room_id,
            "action": "call",
            "player_id": next_turn,
            "amount": 0,
        },
    )

    bb_turn = gm.get_current_turn()
    await action(
        "sid3",
        {
            "room_id": room_id,
            "action": "check",
            "player_id": bb_turn,
            "amount": 0,
        },
    )

    current_state = gm.get_state()
    assert current_state["phase"] in ("Flop", "Turn", "River", "Showdown")


@pytest.mark.asyncio
async def test_raise_and_call_sequence(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    assert current_turn is not None

    await action(
        "sid1",
        {
            "room_id": room_id,
            "action": "raise",
            "player_id": current_turn,
            "amount": 50,
        },
    )

    next_turn = gm.get_current_turn()
    await action(
        "sid2",
        {
            "room_id": room_id,
            "action": "call",
            "player_id": next_turn,
            "amount": 50,
        },
    )

    bb_turn = gm.get_current_turn()
    await action(
        "sid3",
        {
            "room_id": room_id,
            "action": "call",
            "player_id": bb_turn,
            "amount": 50,
        },
    )

    current_state = gm.get_state()
    assert current_state["phase"] in ("Flop", "Turn", "River", "Showdown")


@pytest.mark.asyncio
async def test_all_in_and_call_resolves_hand(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    assert current_turn is not None

    await action(
        "sid1",
        {
            "room_id": room_id,
            "action": "all in",
            "player_id": current_turn,
            "amount": 0,
        },
    )

    next_turn = gm.get_current_turn()
    await action(
        "sid2",
        {
            "room_id": room_id,
            "action": "call",
            "player_id": next_turn,
            "amount": 0,
        },
    )

    bb_turn = gm.get_current_turn()
    await action(
        "sid3",
        {
            "room_id": room_id,
            "action": "call",
            "player_id": bb_turn,
            "amount": 0,
        },
    )

    assert gm.hand_in_progress is False


# Input Validation Tests


@pytest.mark.asyncio
async def test_join_missing_id_emits_error(mock_sio):
    await join("sid1", {"username": "Alice"})
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid join data" in calls[0].args[1]["message"]


@pytest.mark.asyncio
async def test_join_missing_username_emits_error(mock_sio):
    await join("sid1", {"id": 1})
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid join data" in calls[0].args[1]["message"]


@pytest.mark.asyncio
async def test_join_username_too_long_emits_error(mock_sio):
    await join("sid1", {"id": 1, "username": "a" * 33})
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid join data" in calls[0].args[1]["message"]


@pytest.mark.asyncio
async def test_join_empty_username_emits_error(mock_sio):
    await join("sid1", {"id": 1, "username": ""})
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid join data" in calls[0].args[1]["message"]


@pytest.mark.asyncio
async def test_action_missing_fields_emits_error(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started
    await action("sid1", {"room_id": room_id})
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid action data" in calls[0].args[1]["message"]


@pytest.mark.asyncio
async def test_action_negative_amount_emits_error(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started
    current_turn = gm.get_current_turn()
    await action(
        "sid1",
        {
            "room_id": room_id,
            "player_id": current_turn,
            "action": "raise",
            "amount": -50,
        },
    )
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid action data" in calls[0].args[1]["message"]


@pytest.mark.asyncio
async def test_new_hand_missing_room_id_emits_error(mock_sio):
    await new_hand("sid1", {})
    calls = find_emits(mock_sio, "error")
    assert len(calls) == 1
    assert "Invalid new_hand data" in calls[0].args[1]["message"]


# Chip Accounting Tests


def test_chips_conserved_after_fold(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    total_before = sum(p.chips + p.current_bet for p in gm.game.players)
    total_before += sum(pot.amount for pot in gm.game.pots)

    current_turn = gm.get_current_turn()
    gm.submit_action(current_turn, "fold")

    total_after = sum(p.chips + p.current_bet for p in gm.game.players)
    total_after += sum(pot.amount for pot in gm.game.pots)

    assert total_before == total_after


def test_winner_gains_chips_after_fold(mock_sio, room_with_hand_started):
    room_id, _, gm, _ = room_with_hand_started

    current_turn = gm.get_current_turn()
    gm.submit_action(current_turn, "fold")

    next_turn = gm.get_current_turn()
    remaining_ids = {1, 2, 3} - {current_turn, next_turn}
    winner_id = remaining_ids.pop()
    winner_chips_before = gm._get_player(winner_id).chips

    gm.submit_action(next_turn, "fold")

    winner_chips_after = gm._get_player(winner_id).chips

    assert winner_chips_after > winner_chips_before
