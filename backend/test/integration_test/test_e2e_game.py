"""
End-to-End Game Test

Starts a real server, connects real Socket.IO clients,
and plays through a full game to verify everything works
over actual network connections.

Matchmaking creates rooms at 3 players (MIN_PLAYERS = 3).
Friend presence is patched out — no database required.
"""
import asyncio
import threading
import time
import pytest
import socketio
import uvicorn
from unittest.mock import patch

from serverconn.server import sio, rooms, room_ids
from serverconn.matchmaking import MatchmakingQueue
import serverconn.events.connect as connect_mod

app = socketio.ASGIApp(sio)

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9999


@pytest.fixture(scope="module", autouse=True)
def start_server():
    """Start the real server in a background thread with friend lookups patched out."""
    with patch("serverconn.events.connect._get_friend_sids", return_value=[]):
        config = uvicorn.Config(app, host=SERVER_HOST, port=SERVER_PORT, log_level="error")
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        time.sleep(1)
        yield
        server.should_exit = True
        thread.join(timeout=3)


@pytest.fixture(autouse=True)
def clean_state():
    rooms.clear()
    room_ids.clear()
    connect_mod.matchmaking.queue.clear()
    yield
    rooms.clear()
    room_ids.clear()
    connect_mod.matchmaking.queue.clear()


async def create_client(player_id, username):
    """Create and connect a Socket.IO client."""
    client = socketio.AsyncClient()
    events = {
        "room_joined": [],
        "game_state": [],
        "hole_cards": [],
        "your_turn": [],
        "queue_update": [],
        "error": [],
    }

    @client.on("room_joined")
    async def on_joined(data):
        events["room_joined"].append(data)

    @client.on("game_state")
    async def on_state(data):
        events["game_state"].append(data)

    @client.on("hole_cards")
    async def on_cards(data):
        events["hole_cards"].append(data)

    @client.on("your_turn")
    async def on_turn(data):
        events["your_turn"].append(data)

    @client.on("queue_update")
    async def on_queue(data):
        events["queue_update"].append(data)

    @client.on("error")
    async def on_error(data):
        events["error"].append(data)

    await client.connect(f"http://{SERVER_HOST}:{SERVER_PORT}")
    await client.emit("join", {"id": player_id, "username": username})
    return client, events


@pytest.mark.asyncio
async def test_full_game_e2e():
    """
    3 players join → matchmaking creates room → hand starts →
    players act → hand completes → chips conserved.
    """
    clients = []
    all_events = []

    try:
        # 3 players join — matchmaking triggers at 3
        for i in range(1, 4):
            client, events = await create_client(i, f"Player{i}")
            clients.append(client)
            all_events.append(events)
            await asyncio.sleep(0.3)

        # Wait for room creation and hand start
        await asyncio.sleep(1)

        # All 3 players should have received room_joined
        for i, events in enumerate(all_events):
            assert len(events["room_joined"]) >= 1, f"Player {i+1} didn't receive room_joined"

        # All 3 should have received hole cards
        for i, events in enumerate(all_events):
            assert len(events["hole_cards"]) >= 1, f"Player {i+1} didn't receive hole_cards"
            assert len(events["hole_cards"][0]["cards"]) == 2

        # At least one game_state should have been broadcast
        total_states = sum(len(e["game_state"]) for e in all_events)
        assert total_states >= 3, "Not enough game_state events broadcast"

        # Get the room_id from the first player
        room_id = all_events[0]["room_joined"][0]["room_id"]
        assert room_id in rooms

        # Get game manager
        gm = rooms[room_id]["game_state"]
        assert gm.hand_in_progress is True

        # Record total chips before actions
        total_chips = sum(p.chips + p.current_bet for p in gm.game.players)
        total_chips += sum(pot.amount for pot in gm.game.pots)

        # Play through — each player calls or checks when it's their turn
        for _ in range(12):
            current = gm.get_current_turn()
            if current is None:
                break

            player = gm._get_player(current)
            if player is None:
                break

            if gm.game.current_bet > player.current_bet:
                action = "call"
            else:
                action = "check"

            client_index = current - 1
            await clients[client_index].emit("action", {
                "room_id": room_id,
                "player_id": current,
                "action": action,
                "amount": 0,
            })
            await asyncio.sleep(0.2)

        # Wait for all events to propagate
        await asyncio.sleep(1)

        # Verify hand completed
        assert gm.hand_in_progress is False, "Hand should have completed"

        # Verify chip conservation
        total_after = sum(p.chips for p in gm.game.players)
        assert total_after == total_chips, f"Chips not conserved: {total_after} vs {total_chips}"

        # Verify no errors
        for i, events in enumerate(all_events):
            assert len(events["error"]) == 0, f"Player {i+1} received error: {events['error']}"

    finally:
        for client in clients:
            if client.connected:
                await client.disconnect()


@pytest.mark.asyncio
async def test_disconnect_during_game_e2e():
    """
    3 players join → hand starts → player 1 disconnects →
    gets folded → game continues → room cleaned up when empty.
    """
    clients = []
    all_events = []

    try:
        for i in range(1, 4):
            client, events = await create_client(i, f"Player{i}")
            clients.append(client)
            all_events.append(events)
            await asyncio.sleep(0.3)

        await asyncio.sleep(1)

        room_id = all_events[0]["room_joined"][0]["room_id"]
        gm = rooms[room_id]["game_state"]
        assert gm.hand_in_progress is True

        # Player 1 disconnects
        await clients[0].disconnect()
        await asyncio.sleep(0.5)

        # Player 1 should be folded
        p1 = gm._get_player(1)
        assert p1.status.value == "folded"

        # Room should still exist (2 players remain)
        assert room_id in rooms
        assert len(rooms[room_id]["players"]) == 2

        # Remaining players disconnect
        for client in clients[1:]:
            await client.disconnect()
            await asyncio.sleep(0.2)

        await asyncio.sleep(0.5)

        # Room should be cleaned up
        assert room_id not in rooms

    finally:
        for client in clients:
            if client.connected:
                await client.disconnect()


@pytest.mark.asyncio
async def test_matchmaking_queue_e2e():
    """
    2 players join → queued (need 3) → 3rd joins →
    room created → game starts.
    """
    clients = []
    all_events = []

    try:
        # First 2 players — should be queued
        for i in range(1, 3):
            client, events = await create_client(i, f"Player{i}")
            clients.append(client)
            all_events.append(events)
            await asyncio.sleep(0.3)

        await asyncio.sleep(0.5)

        # Should have received queue_update, not room_joined
        for events in all_events:
            assert len(events["queue_update"]) >= 1
            assert len(events["room_joined"]) == 0

        # 3rd player triggers room creation
        client3, events3 = await create_client(3, "Player3")
        clients.append(client3)
        all_events.append(events3)

        await asyncio.sleep(1)

        # All 3 should now have room_joined
        for i, events in enumerate(all_events):
            assert len(events["room_joined"]) >= 1, f"Player {i+1} didn't get room_joined"

        # Game should be running
        assert len(rooms) == 1
        room_id = list(rooms.keys())[0]
        assert rooms[room_id]["game_state"].hand_in_progress is True

    finally:
        for client in clients:
            if client.connected:
                await client.disconnect()