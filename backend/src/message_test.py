"""
Two users message each other over Socket.IO.
Run from the src/ directory: python test_messaging.py

What this script does:
  1. Sends a friend request from user 1 to user 2 via REST
  2. Accepts the friend request via REST
  3. Connects both users via Socket.IO
  4. User 1 messages User 2
  5. User 2 receives it and messages back
  6. Both print what they receive
"""

import threading
import time
import requests
import socketio

BASE = "http://127.0.0.1:8080"

USER_1_ID = 1
USER_2_ID = 2


# ── Step 1 & 2: create friendship via REST ────────────────────────────────────

def setup_friendship():
    # Send friend request
    r = requests.post(f"{BASE}/friends/request", json={
        "from_user_id": USER_1_ID,
        "to_user_id": USER_2_ID,
    })

    if r.status_code == 409:
        print("[setup] Friend request already exists, skipping.")
        # Still need the request_id to accept — fetch pending requests
        r2 = requests.get(f"{BASE}/friends/pending/{USER_2_ID}")
        pending = r2.json().get("pending_requests", [])
        if not pending:
            print("[setup] Already confirmed friends, skipping accept.")
            return
        request_id = pending[0]["request_id"]
    elif r.status_code == 201:
        request_id = r.json()["request_id"]
        print(f"[setup] Friend request sent. request_id={request_id}")
    else:
        print(f"[setup] Unexpected response: {r.status_code} {r.text}")
        return

    # Accept friend request
    r = requests.post(f"{BASE}/friends/accept", json={"request_id": request_id})
    print(f"[setup] {r.json()['message']}")


# ── User 2: connect, wait for message, reply ─────────────────────────────────

def run_user2(ready_event: threading.Event):
    sio2 = socketio.SimpleClient()
    sio2.connect(BASE, auth={"user_id": USER_2_ID})
    print(f"[user2] Connected")

    ready_event.set()  # signal user1 that user2 is ready

    # Wait for user1's message
    event, data = sio2.receive(timeout=10)
    print(f"[user2] Received '{event}': {data}")

    # Reply back
    time.sleep(0.5)
    sio2.emit("private_message", {
        "to_user_id": USER_1_ID,
        "content": "Hey User 1! Got your message!",
    })

    # Wait for send confirmation
    event, data = sio2.receive(timeout=10)
    print(f"[user2] Send confirmed '{event}': {data}")

    sio2.disconnect()
    print("[user2] Disconnected")


# ── User 1: connect, send message, wait for reply ────────────────────────────

def run_user1(ready_event: threading.Event):
    sio1 = socketio.SimpleClient()
    sio1.connect(BASE, auth={"user_id": USER_1_ID})
    print(f"[user1] Connected")

    # Wait until user2 is connected before sending
    ready_event.wait(timeout=5)
    time.sleep(0.3)

    # Send message to user 2
    sio1.emit("private_message", {
        "to_user_id": USER_2_ID,
        "content": "Hey User 2! Can you hear me?",
    })

    # Expect: message_sent confirmation
    event, data = sio1.receive(timeout=10)
    print(f"[user1] Send confirmed '{event}': {data}")

    # Expect: user2's reply arriving as private_message
    event, data = sio1.receive(timeout=10)
    print(f"[user1] Received reply '{event}': {data}")

    sio1.disconnect()
    print("[user1] Disconnected")


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    setup_friendship()
    print()

    ready_event = threading.Event()

    t2 = threading.Thread(target=run_user2, args=(ready_event,))
    t1 = threading.Thread(target=run_user1, args=(ready_event,))

    t2.start()
    time.sleep(0.3)   # give user2 a head start so it's listening before user1 connects
    t1.start()

    t1.join()
    t2.join()

    print("\n[done] Messaging test complete.")