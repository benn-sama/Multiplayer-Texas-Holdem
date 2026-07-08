# import socketio
# import asyncio

# sio = socketio.AsyncSimpleClient()

# async def main():
#     await sio.connect('http://127.0.0.1:8080')
#     await sio.emit('join', {'room': 'test_room'}) 
#     event = await sio.receive() # receive whatever the server is emitting
#     print('Received:', event)
#     await sio.disconnect()

# asyncio.run(main())

"""
Room Management Tests - Create, Join, Leave, Cleanup

Implement Room and RoomManager in src/serverconn/room.py,
then replace the inline classes below with:
    from serverconn.room import Room, RoomManager
"""
from typing import Optional


class Room:
    def __init__(self, room_id: str, max_players: int = 9):
        self.room_id: str = room_id
        self.max_players: int = max_players
        self.players: dict[str, dict] = {}

    def add_player(self, sid: str, user_id: int, username: str) -> bool:
        if len(self.players) >= self.max_players:
            return False
        if sid in self.players:
            return False
        self.players[sid] = {"user_id": user_id, "username": username, "sid": sid}
        return True

    def remove_player(self, sid: str) -> Optional[dict]:
        return self.players.pop(sid, None)

    def get_player_count(self) -> int:
        return len(self.players)

    def is_full(self) -> bool:
        return len(self.players) >= self.max_players

    def get_state(self) -> dict:
        return {
            "room_id": self.room_id,
            "player_count": self.get_player_count(),
            "max_players": self.max_players,
            "players": [
                {"user_id": p["user_id"], "username": p["username"]}
                for p in self.players.values()
            ],
        }


class RoomManager:
    def __init__(self):
        self.rooms: dict[str, Room] = {}
        self._next_id: int = 1

    def create_room(self, max_players: int = 9) -> Room:
        room_id = f"room_{self._next_id}"
        self._next_id += 1
        room = Room(room_id=room_id, max_players=max_players)
        self.rooms[room_id] = room
        return room

    def get_room(self, room_id: str) -> Optional[Room]:
        return self.rooms.get(room_id)

    def remove_room(self, room_id: str) -> bool:
        return self.rooms.pop(room_id, None) is not None

    def find_player_room(self, sid: str) -> Optional[Room]:
        for room in self.rooms.values():
            if sid in room.players:
                return room
        return None


####################################
######## Create Room Tests  ########

def test_create_rooms_with_unique_ids():
    manager = RoomManager()
    room1 = manager.create_room()
    room2 = manager.create_room()
    assert room1.room_id != room2.room_id
    assert room1.get_player_count() == 0
    assert room2.get_player_count() == 0

####################################
######## Join Room Tests  ##########

def test_player_joins_room():
    manager = RoomManager()
    room = manager.create_room()
    result = room.add_player("sid_1", user_id=1, username="alice")
    assert result is True
    assert room.get_player_count() == 1
    assert "sid_1" in room.players

def test_multiple_players_join_room():
    manager = RoomManager()
    room = manager.create_room()
    room.add_player("sid_1", user_id=1, username="alice")
    room.add_player("sid_2", user_id=2, username="bob")
    room.add_player("sid_3", user_id=3, username="charlie")
    assert room.get_player_count() == 3

def test_same_player_cannot_join_twice():
    manager = RoomManager()
    room = manager.create_room()
    first = room.add_player("sid_1", user_id=1, username="alice")
    second = room.add_player("sid_1", user_id=1, username="alice")
    assert first is True
    assert second is False
    assert room.get_player_count() == 1

def test_room_rejects_when_full():
    manager = RoomManager()
    room = manager.create_room(max_players=3)
    room.add_player("sid_1", user_id=1, username="alice")
    room.add_player("sid_2", user_id=2, username="bob")
    room.add_player("sid_3", user_id=3, username="charlie")
    result = room.add_player("sid_4", user_id=4, username="dave")
    assert result is False
    assert room.get_player_count() == 3

####################################
######## Leave Room Tests  #########

def test_player_leaves_room():
    manager = RoomManager()
    room = manager.create_room()
    room.add_player("sid_1", user_id=1, username="alice")
    room.add_player("sid_2", user_id=2, username="bob")
    removed = room.remove_player("sid_1")
    assert removed is not None
    assert removed["username"] == "alice"
    assert room.get_player_count() == 1
    assert room.remove_player("sid_999") is None

def test_room_opens_slot_after_leave():
    manager = RoomManager()
    room = manager.create_room(max_players=2)
    room.add_player("sid_1", user_id=1, username="alice")
    room.add_player("sid_2", user_id=2, username="bob")
    assert room.is_full() is True
    room.remove_player("sid_1")
    assert room.is_full() is False
    result = room.add_player("sid_3", user_id=3, username="charlie")
    assert result is True

def test_find_player_room():
    manager = RoomManager()
    room1 = manager.create_room()
    room2 = manager.create_room()
    room2.add_player("sid_1", user_id=1, username="alice")
    found = manager.find_player_room("sid_1")
    assert found is not None
    assert found.room_id == room2.room_id
    assert manager.find_player_room("sid_999") is None

####################################
######## Room Lifecycle Test  ######

def test_room_lifecycle():
    manager = RoomManager()
    room = manager.create_room()
    room_id = room.room_id
    found = manager.get_room(room_id)
    assert found is not None
    assert found.room_id == room_id
    assert manager.remove_room(room_id) is True
    assert manager.get_room(room_id) is None
    assert manager.remove_room(room_id) is False

    