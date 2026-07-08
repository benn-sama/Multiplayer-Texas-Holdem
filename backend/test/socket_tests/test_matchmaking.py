"""
Matchmaking / Room Join Tests

Architecture: players queue up via MatchmakingQueue. When MIN_PLAYERS (3)
are in the queue, a room is created and the hand starts automatically.
"""
import pytest
from unittest.mock import AsyncMock, patch

from serverconn import server
from serverconn.matchmaking import MatchmakingQueue, create_room, QueueEntry
from serverconn.events.connect import join, disconnect, matchmaking


@pytest.fixture(autouse=True)
def clean_state():
    server.rooms.clear()
    server.room_ids.clear()
    matchmaking.queue.clear()
    yield
    server.rooms.clear()
    server.room_ids.clear()
    matchmaking.queue.clear()


@pytest.fixture
def mock_sio():
    mock = AsyncMock()
    mock.emit = AsyncMock()
    mock.enter_room = AsyncMock()
    mock.get_session = AsyncMock(return_value=None)
    with patch("serverconn.events.connect.sio", mock):
        yield mock


# ── Pure unit tests for MatchmakingQueue ───────────────────────────────��──────

def test_queue_add_and_duplicate_prevention():
    q = MatchmakingQueue()
    q.add("sid_1", 1, "Alice")
    q.add("sid_2", 2, "Bob")
    q.add("sid_3", 1, "AliceDupe")  # duplicate ignored
    assert q.size() == 2
    assert q.get_position(1) == 1
    assert q.get_position(2) == 2
    removed = q.remove_by_sid("sid_1")
    assert removed.player_id == 1
    assert q.size() == 1
    assert q.get_position(2) == 1


def test_pop_group():
    q = MatchmakingQueue()
    for i in range(1, 6):
        q.add(f"sid_{i}", i, f"Player{i}")
    assert q.can_start()
    group = q.pop_group()
    assert len(group) == 3
    assert q.size() == 2
    assert q.is_queued(4)
    assert q.is_queued(5)


# ── Integration tests for the join event handler ──────────────────────────────

# 1. Players queue up; room only created when 3 join
@pytest.mark.asyncio
async def test_three_players_creates_room_and_starts_hand(mock_sio):
    await join("sid_1", {"id": 1, "username": "Alice"})
    assert len(server.rooms) == 0
    assert matchmaking.size() == 1

    await join("sid_2", {"id": 2, "username": "Bob"})
    assert len(server.rooms) == 0
    assert matchmaking.size() == 2

    await join("sid_3", {"id": 3, "username": "Charlie"})
    assert len(server.rooms) == 1
    assert matchmaking.size() == 0
    room_id = list(server.rooms.keys())[0]
    assert server.rooms[room_id]["game_state"].hand_in_progress is True


# 2. Fourth player enters the queue for the next room
@pytest.mark.asyncio
async def test_fourth_player_enters_queue_for_next_room(mock_sio):
    for i in range(1, 4):
        await join(f"sid_{i}", {"id": i, "username": f"P{i}"})

    assert len(server.rooms) == 1
    assert matchmaking.size() == 0

    await join("sid_4", {"id": 4, "username": "P4"})
    assert len(server.rooms) == 1       # still only 1 room
    assert matchmaking.size() == 1      # P4 is waiting in queue
    assert matchmaking.is_queued(4)


# 3. Six players fill two rooms
@pytest.mark.asyncio
async def test_six_players_creates_two_rooms(mock_sio):
    for i in range(1, 7):
        await join(f"sid_{i}", {"id": i, "username": f"P{i}"})
    assert len(server.rooms) == 2
    assert matchmaking.size() == 0
    for room in server.rooms.values():
        assert room["game_state"].hand_in_progress is True


# 4. Duplicate player ID in queue is rejected
@pytest.mark.asyncio
async def test_duplicate_player_rejected(mock_sio):
    await join("sid_1", {"id": 1, "username": "Alice"})
    await join("sid_2", {"id": 1, "username": "AliceDupe"})

    rf_calls = [c for c in mock_sio.emit.call_args_list if c.args[0] == "room_join_failed"]
    assert len(rf_calls) >= 1
    assert "already exists" in rf_calls[0].args[1]["error"]


# 5. Disconnect removes player from the queue
@pytest.mark.asyncio
async def test_disconnect_removes_from_queue(mock_sio):
    await join("sid_1", {"id": 1, "username": "Alice"})
    await join("sid_2", {"id": 2, "username": "Bob"})
    assert matchmaking.size() == 2

    await disconnect("sid_1")
    assert matchmaking.size() == 1
    assert not matchmaking.is_queued(1)
    assert matchmaking.get_position(2) == 1


# 6. Player already in a room is rejected on re-join
@pytest.mark.asyncio
async def test_player_in_room_rejected(mock_sio):
    for i in range(1, 4):
        await join(f"sid_{i}", {"id": i, "username": f"P{i}"})

    mock_sio.emit.reset_mock()
    await join("sid_1b", {"id": 1, "username": "Alice"})

    rf_calls = [c for c in mock_sio.emit.call_args_list if c.args[0] == "room_join_failed"]
    assert len(rf_calls) >= 1
    assert "Already in a room" in rf_calls[0].args[1]["error"]
