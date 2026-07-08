import asyncio
from pydantic import ValidationError

from sqlalchemy import or_
from serverconn.server import sio, rooms, room_ids, online_users, lock
from serverconn.matchmaking import MatchmakingQueue, create_room
from poker.game_manager import GameManager
from poker.schemas import JoinMessage, NewHandMessage, PlayerActionMessage

from db import SessionLocal
from models.friends import Friends


_action_timers: dict[str, asyncio.Task] = {}
matchmaking = MatchmakingQueue()


# ─────────────────────────────────────────────
# Friends helpers (presence broadcast)
# ─────────────────────────────────────────────

def _get_friend_sids(user_id: int) -> list[str]:
    """Sids of all online confirmed friends of user_id."""
    db = SessionLocal()
    try:
        rows = db.query(Friends).filter(
            Friends.friend_confirmation == True,
            or_(Friends.user_1 == user_id, Friends.user_2 == user_id),
        ).all()
    finally:
        db.close()

    sids = []
    for row in rows:
        friend_id = row.user_2 if row.user_1 == user_id else row.user_1
        sid = online_users.get(friend_id)
        if sid:
            sids.append(sid)
    return sids

async def _broadcast_state(room_id: str, state: dict) -> None:
    await sio.emit("game_state", {"game_state": state}, room=room_id)


def _cancel_timer(room_id: str) -> None:
    task = _action_timers.pop(room_id, None)
    if task and not task.done():
        task.cancel()


async def _start_action_timer(room_id: str, player_id: int, timeout: int = 20) -> None:
    _cancel_timer(room_id)

    async def _timer():
        await asyncio.sleep(timeout)
        room = rooms.get(room_id)
        if not room:
            return
        gm: GameManager = room["game_state"]
        await sio.emit(
            "player_timeout", {"player_id": player_id, "room_id": room_id}, room=room_id
        )
        state = gm.fold_player(player_id)
        await _broadcast_state(room_id, state)
        await _prompt_next_turn(room_id, state)

    _action_timers[room_id] = asyncio.create_task(_timer())


async def _prompt_next_turn(room_id: str, state: dict) -> None:
    if state.get("type") in ("hand_over", "showdown_result", "game_over"):
        _cancel_timer(room_id)
        return

    current_player_id = state.get("current_turn")
    if current_player_id is None:
        return

    if not rooms.get(room_id):
        return

    await sio.emit(
        "your_turn",
        {
            "player_id": current_player_id,
            "current_bet": state.get("current_bet", 0),
            "timeout_seconds": 20,
        },
        room=room_id,
    )
    await _start_action_timer(room_id, current_player_id)


async def _deal_hole_cards(room_id: str) -> None:
    room = rooms.get(room_id)
    if not room:
        return
    gm: GameManager = room["game_state"]
    for entry in room["players"]:
        hole_cards = gm.get_player_hand(entry["player_id"])
        await sio.emit("hole_cards", {"cards": hole_cards}, room=entry["sid"])


async def _create_room_from_queue() -> None:
    group = matchmaking.pop_group()
    room_id, gm = create_room(rooms, group)
    room_ids.append(room_id)

    current_state = gm.get_state()
    for entry in group:
        await sio.enter_room(entry.sid, room_id)
        await sio.emit(
            "room_joined",
            {"room_id": room_id, "game_state": current_state},
            room=entry.sid,
        )

    print(f"ROOM CREATED: {room_id} with {len(group)} players")

    state = gm.start_hand()
    await _broadcast_state(room_id, state)
    await _deal_hole_cards(room_id)
    await _prompt_next_turn(room_id, state)


async def _broadcast_queue_updates() -> None:
    for i, entry in enumerate(matchmaking.queue):
        await sio.emit(
            "queue_update",
            {"position": i + 1, "queue_size": matchmaking.size(), "needed": 3},
            room=entry.sid,
        )


# ─────────────────────────────────────────────
# connect  (UNIFIED — presence + session)
# ─────────────────────────────────────────────

@sio.event
async def connect(sid: str, environ: dict, auth: dict | None = None):
    """
    Single source of truth for connect.
    auth = { "user_id": <int> }   (optional but strongly recommended)
    """
    user_id: int | None = None
    if auth and "user_id" in auth:
        try:
            user_id = int(auth["user_id"])
        except (TypeError, ValueError):
            user_id = None

    await sio.save_session(sid, {"user_id": user_id})

    if user_id is not None:
        with lock:
            online_users[user_id] = sid

        for friend_sid in _get_friend_sids(user_id):
            await sio.emit(
                "presence_update",
                {"user_id": user_id, "status": "online"},
                to=friend_sid,
            )
        print(f"[connect] user_id={user_id} sid={sid}")
    else:
        print(f"[connect] anonymous sid={sid}")


# ─────────────────────────────────────────────
# disconnect  (UNIFIED — presence + matchmaking + room cleanup)
# ─────────────────────────────────────────────

@sio.on("disconnect")
async def disconnect(sid: str):
    session = await sio.get_session(sid)
    user_id: int | None = session.get("user_id") if session else None

    if user_id is not None:
        with lock:
            online_users.pop(user_id, None)
        for friend_sid in _get_friend_sids(user_id):
            await sio.emit(
                "presence_update",
                {"user_id": user_id, "status": "offline"},
                to=friend_sid,
            )

    removed = matchmaking.remove_by_sid(sid)
    if removed:
        print(f"Player {removed.player_id} removed from matchmaking queue")
        await _broadcast_queue_updates()
        return

    for room_id, room in list(rooms.items()):
        match = next((e for e in room["players"] if e["sid"] == sid), None)
        if not match:
            continue

        room["players"].remove(match)
        player_id = match["player_id"]
        gm: GameManager = room["game_state"]

        if gm.hand_in_progress:
            _cancel_timer(room_id)
            state = gm.fold_player(player_id)
            await _broadcast_state(room_id, state)
            await _prompt_next_turn(room_id, state)
        else:
            room["new_hand_votes"].discard(player_id)
            all_player_ids = {e["player_id"] for e in room["players"]}
            if all_player_ids and room["new_hand_votes"] >= all_player_ids and not gm.game_over:
                room["new_hand_votes"].clear()
                state = gm.new_hand()
                await _broadcast_state(room_id, state)
                await _deal_hole_cards(room_id)
                await _prompt_next_turn(room_id, state)

        print(f"Player {player_id} disconnected from room {room_id}")

        if not room["players"]:
            rooms.pop(room_id, None)
            if room_id in room_ids:
                room_ids.remove(room_id)
            _cancel_timer(room_id)
        return


# ─────────────────────────────────────────────
# join
# ─────────────────────────────────────────────

@sio.on("join")
async def join(sid, data: dict):
    try:
        msg = JoinMessage.model_validate(data)
    except ValidationError as e:
        await sio.emit("error", {"message": "Invalid join data", "details": e.errors()}, room=sid)
        return

    player_id = msg.id
    username = msg.username

    for room in rooms.values():
        if any(e["player_id"] == player_id for e in room["players"]):
            await sio.emit("room_join_failed", {"error": "Already in a room"}, room=sid)
            return

    if matchmaking.is_queued(player_id):
        await sio.emit(
            "room_join_failed",
            {"error": f"Player with id {player_id} already exists"},
            room=sid,
        )
        return

    matchmaking.add(sid, player_id, username)
    position = matchmaking.get_position(player_id)
    print(f"USER '{username}' (id={player_id}) added to queue (position {position})")

    if matchmaking.can_start():
        await _create_room_from_queue()
    else:
        await _broadcast_queue_updates()


# ─────────────────────────────────────────────
# action
# ─────────────────────────────────────────────

@sio.on("action")
async def action(sid, data: dict):
    try:
        msg = PlayerActionMessage.model_validate(data)
    except ValidationError as e:
        await sio.emit("error", {"message": "Invalid action data", "details": e.errors()}, room=sid)
        return

    room_id = msg.room_id
    player_id = msg.player_id
    act = msg.action
    amount = msg.amount

    room = rooms.get(room_id)
    if not room:
        await sio.emit("error", {"message": "Room not found"}, room=sid)
        return

    gm: GameManager = room["game_state"]
    _cancel_timer(room_id)

    state = gm.submit_action(player_id, act, amount)

    if state.get("type") == "error":
        await sio.emit("error", {"message": state["message"]}, room=sid)
        await _start_action_timer(room_id, player_id)
        return

    # Action log
    try:
        player_name = f"Player {player_id}"
        for p in state.get("players", []):
            if p.get("id") == player_id:
                player_name = p.get("username", f"Player {player_id}")
                break

        action_value = act.value if hasattr(act, "value") else str(act)
        action_text = {
            "raise": f"Raised {amount} chips",
            "call":  "Called",
            "check": "Checked",
            "fold":  "Folded",
            "all in": "Went all in",
        }.get(action_value, action_value.capitalize())

        await sio.emit(
            "action_log",
            {"player_name": player_name, "message": f"{player_name}: {action_text}"},
            room=room_id,
        )
    except Exception as e:
        print("ACTION LOG ERROR:", e)

    await _broadcast_state(room_id, state)
    await _prompt_next_turn(room_id, state)


# ─────────────────────────────────────────────
# new_hand
# ─────────────────────────────────────────────

@sio.on("new_hand")
async def new_hand(sid, data: dict):
    try:
        msg = NewHandMessage.model_validate(data)
    except ValidationError as e:
        await sio.emit("error", {"message": "Invalid new_hand data", "details": e.errors()}, room=sid)
        return

    room_id = msg.room_id
    room = rooms.get(room_id)
    if not room:
        await sio.emit("error", {"message": "Room not found"}, room=sid)
        return

    gm: GameManager = room["game_state"]
    if gm.hand_in_progress or gm.game_over:
        return

    voter = next((e for e in room["players"] if e["sid"] == sid), None)
    if voter is None:
        return
    room["new_hand_votes"].add(voter["player_id"])

    all_player_ids = {e["player_id"] for e in room["players"]}
    if room["new_hand_votes"] >= all_player_ids:
        room["new_hand_votes"].clear()
        _cancel_timer(room_id)
        state = gm.new_hand()
        await _broadcast_state(room_id, state)
        #Added to prevent users from continuing if their chip count is at 0.
        if gm.game_over:
            return
        await _deal_hole_cards(room_id)
        await _prompt_next_turn(room_id, state)


# ─────────────────────────────────────────────
# game_chat_message
# ─────────────────────────────────────────────

@sio.on("game_chat_message")
async def game_chat_message(sid, data: dict):
    room_id = data.get("room_id")

    if not room_id:
        return

    # Attach username from session (safer than trusting client)
    session = await sio.get_session(sid)
    user_id = session.get("user_id") if session else None

    # Broadcast to everyone in the room
    await sio.emit("game_chat_message", data, room=room_id)
