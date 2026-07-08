from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, patch

from poker.game_manager import GameManager
from poker.poker_player import PlayerStatus
from poker.betting import PlayerAction
from serverconn.events.connect import join, action, disconnect


@pytest.fixture(autouse=True)
def clean_rooms():
    from serverconn.server import rooms, room_ids

    rooms.clear()
    room_ids.clear()
    yield rooms, room_ids
    rooms.clear()
    room_ids.clear()


@pytest.fixture(autouse=True)
def mock_sio():
    with patch("serverconn.server.sio") as _sio:
        _sio.emit = AsyncMock()
        _sio.enter_room = AsyncMock()
        _sio.get_session = AsyncMock(return_value=None)
        with patch("serverconn.events.connect.sio", _sio):
            yield _sio


@pytest.mark.asyncio
async def test_join_play_disconnect(clean_rooms, mock_sio):

    rooms, _ = clean_rooms

    # 1. Three players join → hand auto-starts
    await join("sid_1", {"id": 1, "username": "Alice"})
    await join("sid_2", {"id": 2, "username": "Bob"})
    await join("sid_3", {"id": 3, "username": "Carol"})

    assert len(rooms) == 1
    room_id = list(rooms.keys())[0]
    gm: GameManager = rooms[room_id]["game_state"]
    assert gm.hand_in_progress is True

    for pid in (1, 2, 3):
        assert len(gm.get_player_hand(pid)) == 2

    gs_calls = [c for c in mock_sio.emit.call_args_list if c[0][0] == "game_state"]
    assert len(gs_calls) >= 1

    # 2. Each player acts once (call / check)
    total_chips_before = (
        sum(p.chips for p in gm.game.players)
        + sum(pot.amount for pot in gm.game.pots)
        + sum(p.current_bet for p in gm.game.players)
    )
    actions_taken = 0

    for _ in range(3):
        current = gm.get_current_turn()
        if current is None:
            break

        player = gm._get_player(current)
        assert player is not None

        if gm.game.current_bet > player.current_bet:
            act = PlayerAction.CALL.value
        else:
            act = PlayerAction.CHECK.value

        sid = f"sid_{current}"
        await action(
            sid,
            {
                "room_id": room_id,
                "player_id": current,
                "action": act,
            },
        )
        actions_taken += 1

    assert actions_taken >= 1  # at least one real action processed

    # 3. Player 1 disconnects → gets folded

    p1 = gm._get_player(1)
    assert p1 is not None

    p1_was_active = p1.status == PlayerStatus.ACTIVE
    await disconnect("sid_1")

    if p1_was_active:
        assert p1.status == PlayerStatus.FOLDED

    # Room still exists (2 players remain)
    assert room_id in rooms
    assert len(rooms[room_id]["players"]) == 2

    # 4. Remaining players disconnect
    await disconnect("sid_2")
    await disconnect("sid_3")

    assert len(rooms) == 0

    # 5. Chip conservation held throughout
    total_chips_after = sum(p.chips for p in gm.game.players)
    assert total_chips_after == total_chips_before
