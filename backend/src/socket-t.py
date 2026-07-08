import socketio
import asyncio

sio = socketio.AsyncClient()

# ── Config ────────────────────────────────────────────────────────────────────
PLAYER_ID = 1
USERNAME = "green"
SERVER_URL = "http://127.0.0.1:8080"

# Runtime state
current_room_id = None
my_turn = False
my_hole_cards = []          # private — only this client knows these

# ── Card display ──────────────────────────────────────────────────────────────

SUIT_SYMBOLS = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
RED_SUITS = {"h", "d"}

def format_card(card: str) -> str:
    """
    Expects cards in the format your Card.__str__ produces, e.g. 'Ah', 'Td', '2s'.
    Converts to a padded display string with suit symbol.
    """
    if not card or len(card) < 2:
        return card
    rank = card[:-1]
    suit = card[-1].lower()
    symbol = SUIT_SYMBOLS.get(suit, suit)
    return f"{rank}{symbol}"

def render_cards(cards: list[str], label: str = "") -> str:
    if not cards:
        return f"{label}: (none)" if label else "(none)"
    formatted = "  ".join(format_card(c) for c in cards)
    return f"{label}: [ {formatted} ]" if label else f"[ {formatted} ]"

def render_hand_box(hole_cards: list[str], community_cards: list[str]) -> str:
    """Render a simple ASCII card display."""
    lines = []
    lines.append("┌─────────────────────────────────────────┐")
    lines.append(f"│  Your hand  {render_cards(hole_cards):<29}│")

    # Community cards split by street
    num = len(community_cards)
    flop  = community_cards[:3] if num >= 3 else []
    turn  = [community_cards[3]] if num >= 4 else []
    river = [community_cards[4]] if num >= 5 else []

    flop_str  = render_cards(flop)  if flop  else "[ _ _ _ ]"
    turn_str  = render_cards(turn)  if turn  else "[ _ ]"
    river_str = render_cards(river) if river else "[ _ ]"

    lines.append(f"│  Flop  {flop_str:<34}│")
    lines.append(f"│  Turn  {turn_str:<34}│")
    lines.append(f"│  River {river_str:<34}│")
    lines.append("└─────────────────────────────────────────┘")
    return "\n".join(lines)

# ── Event handlers ────────────────────────────────────────────────────────────

@sio.on("room_joined") # type: ignore
async def on_room_joined(data):
    global current_room_id
    current_room_id = data["room_id"]
    print(f"\n✅ Joined room: {current_room_id}")
    print_game_state(data["game_state"])
    print("\n⏳ Waiting for another player to join...\n")


@sio.on("room_join_failed") # type: ignore
async def on_join_failed(data):
    print(f"\n❌ Failed to join room: {data['error']}")


@sio.on("hole_cards") # type: ignore
async def on_hole_cards(data):
    global my_hole_cards
    my_hole_cards = data["cards"]
    print(f"\n🃏 Your hole cards dealt: {render_cards(my_hole_cards)}")


@sio.on("game_state")# type: ignore
async def on_game_state(data):
    print("\n📋 Game state updated:")
    print_game_state(data["game_state"])


@sio.on("your_turn") # type: ignore
async def on_your_turn(data):
    global my_turn

    acting_player_id = data["player_id"]
    current_bet = data["current_bet"]
    timeout = data["timeout_seconds"]

    if acting_player_id != PLAYER_ID:
        print(f"\n⏳ Waiting for player {acting_player_id} to act... ({timeout}s)")
        my_turn = False
        return

    my_turn = True
    print(f"\n🎯 YOUR TURN! ({timeout}s to act)")
    print(f"  Actions: fold | check | call | raise <amount> | all_in")

    action, amount = await prompt_action()
    my_turn = False

    if current_room_id is None:
        print("❌ Not in a room")
        return

    await sio.emit("action", {
        "room_id": current_room_id,
        "player_id": PLAYER_ID,
        "action": action,
        "amount": amount,
    })
    print(f"📤 Sent action: {action}" + (f" {amount}" if amount else ""))


@sio.on("player_timeout") # type: ignore
async def on_player_timeout(data):
    pid = data["player_id"]
    if pid == PLAYER_ID:
        print("\n⏰ You timed out and were auto-folded!")
    else:
        print(f"\n⏰ Player {pid} timed out and was auto-folded.")


@sio.on("error") # type: ignore
async def on_error(data):
    print(f"\n⚠️  Server error: {data['message']}")


# ── Helpers ───────────────────────────────────────────────────────────────────

def print_game_state(state: dict):
    if not state:
        return

    community = state.get("community_cards", [])
    print(render_hand_box(my_hole_cards, community))

    print(f"  Phase        : {state.get('phase', '?')}")
    print(f"  Current bet  : {state.get('current_bet', 0)}")
    print(f"  Current turn : {state.get('current_turn')}")

    for pot in state.get("pots", []):
        print(f"  Pot          : {pot['amount']} chips  (eligible: {pot['eligible_players']})")

    print("  Players:")
    for p in state.get("players", []):
        marker = " ← YOU" if p["id"] == PLAYER_ID else ""
        print(f"    [{p['status']:8}] {p['username']:<12} chips={p['chips']}  bet={p['current_bet']}{marker}")

    event_type = state.get("type", "")
    if event_type == "hand_over":
        print("\n🏁 Hand over!")
    elif event_type == "showdown_result":
        print("\n🃏 Showdown!")
        for w in state.get("winners", []):
            marker = " ← YOU" if w["id"] == PLAYER_ID else ""
            print(f"  🏆 {w['username']} won {w['chips_won']} chips (total: {w['chips']}){marker}")
        # Reveal all hole cards shared by server at showdown
        for pid, cards in state.get("hole_cards", {}).items():
            label = "Your cards" if int(pid) == PLAYER_ID else f"Player {pid}"
            print(f"  {label}: {render_cards(cards)}")
    elif event_type == "game_over":
        print("\n🎮 Game over!")


async def prompt_action() -> tuple[str, int]:
    loop = asyncio.get_event_loop()

    def _read():
        raw = input("  > ").strip().lower()
        parts = raw.split()
        if not parts:
            return "fold", 0
        action = parts[0]
        amount = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        return action, amount

    return await loop.run_in_executor(None, _read)


# ── Entry point ───────────────────────────────────────────────────────────────

async def main():
    await sio.connect(SERVER_URL)
    print(f"🔌 Connected as '{USERNAME}' (id={PLAYER_ID})")
    await sio.emit("join", {"id": PLAYER_ID, "username": USERNAME})
    await sio.wait()


asyncio.run(main())
"""

The key additions:

**`hole_cards` event** — stored in `my_hole_cards` on the client. Since the server sends this only to the individual socket, no other player ever sees your cards.

**`render_hand_box`** — prints a framed display every time state updates, showing your hole cards alongside community cards split by street (flop/turn/river slots are blank `_` until dealt).

**Showdown reveal** — `_resolve_showdown()` in `GameManager` already returns `hole_cards` in the state dict with all non-folded players' cards. The client reads those and prints them when `event_type == "showdown_result"`.

A sample render mid-hand would look like:
```
┌─────────────────────────────────────────┐
│  Your hand  [ A♠  K♥ ]                 │
│  Flop  [ 7♦  2♣  J♠ ]                 │
│  Turn  [ _ ]                            │
│  River [ _ ]                            │
└─────────────────────────────────────────┘
"""