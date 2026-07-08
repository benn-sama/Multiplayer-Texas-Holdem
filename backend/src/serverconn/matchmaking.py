"""
Matchmaking Queue — routes players into rooms.

Flow:
  1. Player calls queue_player(sid, player_id, username)
  2. Add to the waiting queue
  3. If the queue reaches MIN_PLAYERS, pop them, create a room, start the game
  4. Rooms are locked once the game starts — no late joining
"""
from __future__ import annotations
import uuid
from typing import Optional
from dataclasses import dataclass

from poker.game_manager import GameManager


MIN_PLAYERS = 3
MAX_PLAYERS = 3


@dataclass
class QueueEntry:
    sid: str
    player_id: int
    username: str


class MatchmakingQueue:
    def __init__(self):
        self.queue: list[QueueEntry] = []

    def add(self, sid: str, player_id: int, username: str) -> None:
        """Add a player to the waiting queue."""
        if any(e.player_id == player_id for e in self.queue):
            return
        self.queue.append(QueueEntry(sid=sid, player_id=player_id, username=username))

    def remove_by_sid(self, sid: str) -> Optional[QueueEntry]:
        """Remove a player from the queue by their socket ID."""
        for entry in self.queue:
            if entry.sid == sid:
                self.queue.remove(entry)
                return entry
        return None

    def is_queued(self, player_id: int) -> bool:
        return any(e.player_id == player_id for e in self.queue)

    def size(self) -> int:
        return len(self.queue)

    def get_position(self, player_id: int) -> int:
        """Returns 1-based queue position, or -1 if not found."""
        for i, entry in enumerate(self.queue):
            if entry.player_id == player_id:
                return i + 1
        return -1

    def can_start(self) -> bool:
        return len(self.queue) >= MIN_PLAYERS

    def pop_group(self) -> list[QueueEntry]:
        """Pop MIN_PLAYERS from the front of the queue."""
        group = self.queue[:MIN_PLAYERS]
        self.queue = self.queue[MIN_PLAYERS:]
        return group


def create_room(rooms: dict, group: list[QueueEntry]) -> tuple[str, GameManager]:
    """Create a new locked room with the given players."""
    room_id = str(uuid.uuid4())
    gm = GameManager()

    for entry in group:
        gm.add_player(entry.player_id, entry.username)

    rooms[room_id] = {
        "players": [
            {"sid": entry.sid, "player_id": entry.player_id}
            for entry in group
        ],
        "game_state": gm,
        "new_hand_votes": set(),
    }

    return room_id, gm