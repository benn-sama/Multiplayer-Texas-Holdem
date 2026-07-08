import socketio
import threading

rooms = {}    # server remembers rooms
room_ids = []  # server remembers the room id


# Maps user_id (int) -> socket sid so we can emit directly to a user
online_users: dict[int, str] = {}

# a lock to make sure no duplicate rooms
lock = threading.Lock()

sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')