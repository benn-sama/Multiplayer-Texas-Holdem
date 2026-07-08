"""
GameManager - Single entry point for WebSocket events to interact with poker logic.

WebSocket events only talk to GameManager. GameManager talks to everything else.

    WebSocket events
          ↓
      GameManager
          ↓
    PokerGame / Phases / BettingRound / Deck / etc.
"""
from __future__ import annotations
from typing import Optional

from .poker_game import PokerGame
from .poker_player import PokerPlayer, PlayerStatus
from .phases import PreFlop, Showdown
from .betting import PlayerAction
from .deck import Deck
from .pot import Pot


class GameManager:
    def __init__(self, small_blind: int = 1, big_blind: int = 2):
        """
        Initialize an empty game. Add players with add_player() before
        calling start_hand() — at least 2 players are required to begin.
        """
        self.poker_players: list[PokerPlayer] = []
        self.usernames: dict[int, str] = {}
        self.game: PokerGame = PokerGame(PreFlop(), self.poker_players, small_blind, big_blind)
        self.game.deck = Deck()
        self.hand_in_progress: bool = False
        self.game_over: bool = False

        # Turn tracking
        self._needs_to_act: list[int] = []
        self._current_player_id: Optional[int] = None
        self._waiting_for_action: bool = False
        self._phase_name: str = "PreFlop"
        # Track BB player id so we can grant the option preflop
        self._bb_player_id: Optional[int] = None

    # ================================
    # Game Flow
    # ================================

    def start_hand(self) -> dict:
        """Start a new hand. Returns the initial game state."""
        if len(self.game.players) < 2:
            return {"type": "error", "message": "At least 2 players are required to start a hand"}

        self.hand_in_progress = True

        # Post blinds
        players = self.game.players
        num = len(players)
        sb = players[(self.game.dealer_index + 1) % num]
        bb = players[(self.game.dealer_index + 2) % num]

        sb.bet(min(self.game.small_blind, sb.chips))
        bb.bet(min(self.game.big_blind, bb.chips))
        self.game.current_bet = self.game.big_blind

        # Remember BB so we can grant them the option if no raise occurs
        self._bb_player_id = bb.id

        # Deal hole cards
        for player in self.game.players:
            player.hole_cards = [self.game.deck.draw(), self.game.deck.draw()]

        # Set up first betting round — UTG acts first preflop
        self._phase_name = "PreFlop"
        starting_index = (self.game.dealer_index + 3) % num
        self._setup_betting_round(starting_index, is_preflop=True)

        return self._build_state("hand_started")

    def submit_action(self, player_id: int, action: str, amount: int = 0) -> dict:
        """
        Submit a player's action. Returns updated game state.
        Called by WebSocket event handler when a player acts.
        """
        if not self._waiting_for_action:
            return {"type": "error", "message": "No action expected right now"}

        if player_id != self._current_player_id:
            return {"type": "error", "message": "Not your turn"}

        player = self._get_player(player_id)
        if player is None:
            return {"type": "error", "message": "Player not found"}

        try:
            action_enum = PlayerAction(action)
            self._apply_action(player, action_enum, amount)
        except ValueError as e:
            return {"type": "error", "message": str(e)}

        # Check if hand is over (everyone folded)
        non_folded = [p for p in self.game.players if p.status != PlayerStatus.FOLDED]
        if len(non_folded) <= 1:
            self._collect_bets()
            self._award_last_player()
            self.hand_in_progress = False
            self._waiting_for_action = False
            return self._build_state("hand_over")

        return self._advance()

    def fold_player(self, player_id: int) -> dict:
        """Force-fold a player (e.g., on disconnect). Returns updated state."""
        player = self._get_player(player_id)
        if player and player.status != PlayerStatus.FOLDED:
            player.fold()

            non_folded = [p for p in self.game.players if p.status != PlayerStatus.FOLDED]
            if len(non_folded) <= 1:
                self._collect_bets()
                self._award_last_player()
                self.hand_in_progress = False
                self._waiting_for_action = False
                return self._build_state("hand_over")

            if player_id == self._current_player_id:
                return self._advance()

            if player_id in self._needs_to_act:
                self._needs_to_act.remove(player_id)

        return self._build_state("player_folded")

    def new_hand(self) -> dict:
        """Reset for a new hand. Rotates dealer and deals fresh."""
        # Remove eliminated players
        self.game.players = [p for p in self.game.players if p.chips > 0]
        self.poker_players = self.game.players

        if len(self.game.players) < 2:
            self.game_over = True
            return self._build_state("game_over")

        # Reset all players
        for p in self.game.players:
            p.reset_for_new_hand()

        # Rotate dealer within the surviving player list
        self.game.dealer_index = (self.game.dealer_index + 1) % len(self.game.players)

        # Fresh deck and pots
        self.game.deck = Deck()
        self.game.pots = [Pot()]
        self.game.community_cards = []
        self.game.current_bet = 0
        self._bb_player_id = None
        self.game.transition_to(PreFlop())

        return self.start_hand()

    def add_player(self, player_id: int, username: str) -> dict:
        """
        Add a new player to the game.

        All players start with 1000 chips.

        Only allowed at two moments:
          1. Between hands (hand_in_progress is False)
          2. Between streets — after community cards are dealt but before the
             next betting round begins (waiting_for_action is False but
             hand_in_progress is True and phase is Flop, Turn, or River)

        The new player is dealt in from the next hand; they do NOT participate
        in the current hand if one is running. They are added to game.players
        immediately but with FOLDED status so the active hand ignores them.

        Raises ValueError on a duplicate player ID or if called at an
        illegal moment (e.g. mid-betting-round).
        """
        STARTING_CHIPS = 1000

        # ── Guard: only allow at legal moments ──────────────────────────────
        if self.hand_in_progress and self._waiting_for_action:
            raise ValueError(
                "Cannot add a player while a betting round is in progress. "
                "Wait until the hand ends or until community cards are dealt."
            )

        # ── Guard: duplicate ID ──────────────────────────────────────────────
        if any(p.id == player_id for p in self.game.players):
            raise ValueError(f"Player with id {player_id} already exists")

        new_player = PokerPlayer(
            id=player_id,
            seat_position=len(self.game.players),
            chips=STARTING_CHIPS,
        )
        self.usernames[player_id] = username

        if self.hand_in_progress:
            new_player.status = PlayerStatus.FOLDED
            self.game.players.append(new_player)
            self.poker_players = self.game.players
            return self._build_state("player_added_next_hand")
        else:
            self.game.players.append(new_player)
            self.poker_players = self.game.players
            return self._build_state("player_added")

    # ================================
    # State
    # ================================

    def get_state(self) -> dict:
        """Get full game state for broadcasting."""
        return self._build_state("game_state")

    def get_player_hand(self, player_id: int) -> list[str]:
        """Get a specific player's hole cards (private — only send to that player)."""
        player = self._get_player(player_id)
        if player:
            return [str(c) for c in player.hole_cards]
        return []

    def get_current_turn(self) -> Optional[int]:
        """Get the player ID whose turn it is, or None."""
        return self._current_player_id if self._waiting_for_action else None

    # ================================
    # Internal helpers
    # ================================

    def _get_player(self, player_id: int) -> Optional[PokerPlayer]:
        for p in self.game.players:
            if p.id == player_id:
                return p
        return None

    def _award_last_player(self) -> None:
        """Give all pot money to the sole non-folded player."""
        active = [p for p in self.game.players if p.status != PlayerStatus.FOLDED]
        if len(active) == 1:
            for pot in self.game.pots:
                active[0].chips += pot.amount
                pot.amount = 0

    def _setup_betting_round(self, starting_index: int = 0, is_preflop: bool = False) -> None:
        """
        Prepare the betting round by determining who needs to act.

        Preflop: BB is already "in" for the big blind. If no raise occurs they
        get the option (a chance to raise). We add them last in the queue so
        they act after everyone else — if someone raises, _reopen_action puts
        everyone back in including BB.

        Postflop: reset each player's current_bet to 0 before building the queue.
        """
        if not is_preflop:
            # Reset per-player bets for the new street
            for p in self.game.players:
                p.current_bet = 0

        active = [
            p for p in self.game.players
            if p.status == PlayerStatus.ACTIVE and p.chips > 0
        ]

        num = len(self.game.players)

        if is_preflop:
            # Queue everyone except BB in seat order, then append BB at the end
            # so they get their option if no one raises.
            ordered: list[int] = []
            for i in range(num):
                p = self.game.players[(starting_index + i) % num]
                if p.status == PlayerStatus.ACTIVE and p.chips > 0 and p.id != self._bb_player_id:
                    ordered.append(p.id)
            # BB gets the option at the end (only if they still have chips)
            bb = self._get_player(self._bb_player_id)
            if bb and bb.status == PlayerStatus.ACTIVE and bb.chips > 0:
                ordered.append(bb.id)
        else:
            ordered = []
            for i in range(num):
                p = self.game.players[(starting_index + i) % num]
                if p.id in {a.id for a in active}:
                    ordered.append(p.id)

        self._needs_to_act = ordered

        if self._needs_to_act:
            self._current_player_id = self._needs_to_act[0]
            self._waiting_for_action = True
        else:
            # Everyone is all-in — no betting needed
            self._waiting_for_action = False
            self._current_player_id = None

    def _apply_action(self, player: PokerPlayer, action: PlayerAction, amount: int) -> None:
        """Apply a single action to the game state."""
        match action:
            case PlayerAction.FOLD:
                player.fold()
            case PlayerAction.CHECK:
                if self.game.current_bet != player.current_bet:
                    raise ValueError("Cannot check — there is a bet to match")
            case PlayerAction.CALL:
                call_amount = max(0, self.game.current_bet - player.current_bet)
                player.bet(min(call_amount, player.chips))
            case PlayerAction.RAISE:
                if amount <= self.game.current_bet:
                    raise ValueError(f"Raise {amount} must exceed current bet {self.game.current_bet}")
                increment = amount - player.current_bet
                player.bet(increment)
                self.game.current_bet = amount
                self._reopen_action(player.id)
            case PlayerAction.ALL_IN:
                player.bet(player.chips)
                if player.current_bet > self.game.current_bet:
                    self.game.current_bet = player.current_bet
                    self._reopen_action(player.id)

    def _reopen_action(self, except_player_id: int) -> None:
        """After a raise/all-in, everyone else who is still active needs to act again."""
        for p in self.game.players:
            if (p.id != except_player_id
                    and p.status == PlayerStatus.ACTIVE
                    and p.chips > 0
                    and p.id not in self._needs_to_act):
                self._needs_to_act.append(p.id)

    def _advance(self) -> dict:
        """Move to the next player or the next phase."""
        if self._current_player_id in self._needs_to_act:
            self._needs_to_act.remove(self._current_player_id)

        # Drop folded / all-in players from the queue
        self._needs_to_act = [
            pid for pid in self._needs_to_act
            if self._get_player(pid) and self._get_player(pid).status == PlayerStatus.ACTIVE
        ]

        if self._needs_to_act:
            self._current_player_id = self._needs_to_act[0]
            self._waiting_for_action = True
            return self._build_state("your_turn")

        # Betting round over — collect bets
        self._collect_bets()
        self._waiting_for_action = False
        self._current_player_id = None

        # Only one player left?
        non_folded = [p for p in self.game.players if p.status != PlayerStatus.FOLDED]
        if len(non_folded) <= 1:
            self._award_last_player()
            self.hand_in_progress = False
            return self._build_state("hand_over")

        return self._advance_phase()

    def _all_remaining_are_allin(self) -> bool:
        """True when no more betting is possible (≤1 player can still act)."""
        can_act = [
            p for p in self.game.players
            if p.status == PlayerStatus.ACTIVE and p.chips > 0
        ]
        return len(can_act) <= 1

    def _advance_phase(self) -> dict:
        """Deal community cards and set up the next betting round (or fast-forward if all-in)."""
        phase = self._phase_name

        if phase == "PreFlop":
            self._phase_name = "Flop"
            self.game.deck.draw()  # burn
            for _ in range(3):
                self.game.community_cards.append(self.game.deck.draw())
            if self._all_remaining_are_allin():
                return self._advance_phase()  # fast-forward
            self._setup_betting_round()
            return self._build_state("phase_change")

        elif phase == "Flop":
            self._phase_name = "Turn"
            self.game.deck.draw()  # burn
            self.game.community_cards.append(self.game.deck.draw())
            if self._all_remaining_are_allin():
                return self._advance_phase()
            self._setup_betting_round()
            return self._build_state("phase_change")

        elif phase == "Turn":
            self._phase_name = "River"
            self.game.deck.draw()  # burn
            self.game.community_cards.append(self.game.deck.draw())
            if self._all_remaining_are_allin():
                return self._advance_phase()
            self._setup_betting_round()
            return self._build_state("phase_change")

        elif phase == "River":
            self._phase_name = "Showdown"
            return self._resolve_showdown()

        return self._build_state("phase_change")

    def _resolve_showdown(self) -> dict:
        """Run the showdown and report the winners with their chip counts."""
        # Snapshot chip counts before Showdown distributes winnings
        chips_before = {p.id: p.chips for p in self.game.players}

        self.game.transition_to(Showdown())
        self.game._phase.start()
        self.hand_in_progress = False

        # Winners are players whose chip count increased
        winners = []
        for p in self.game.players:
            if p.chips > chips_before[p.id]:
                winners.append({
                    "id": p.id,
                    "username": self.usernames.get(p.id, ""),
                    "chips_won": p.chips - chips_before[p.id],
                    "chips": p.chips,
                })

        state = self._build_state("showdown_result")
        state["winners"] = winners
        # Expose all hole cards for the showdown
        state["hole_cards"] = {
            p.id: [str(c) for c in p.hole_cards]
            for p in self.game.players
            if p.status != PlayerStatus.FOLDED
        }
        return state

    def _collect_bets(self) -> None:
        """
        Collect all outstanding bets into side pots.

        Players are sorted by their current_bet so that the smallest all-in
        anchors the main pot, with excess going into side pots. eligible_players
        is unioned (not replaced) so earlier contributions are preserved.
        """
        players = [p for p in self.game.players if p.current_bet > 0]
        first_pot = True

        while players:
            min_bet = min(p.current_bet for p in players)

            if first_pot:
                pot = self.game.pots[-1]
                first_pot = False
            else:
                pot = Pot()
                self.game.pots.append(pot)

            pot.amount += min_bet * len(players)
            # Union — don't overwrite existing eligible players from prior streets
            pot.eligible_players |= {p.id for p in players}

            for p in players:
                p.current_bet -= min_bet

            players = [p for p in players if p.current_bet > 0]

        self.game.current_bet = 0

    def _build_state(self, event_type: str) -> dict:
        """Build the game state dict for broadcasting."""
        num = len(self.game.players)
        dealer_idx = self.game.dealer_index % num if num > 0 else 0
        return {
            "type": event_type,
            "phase": self._phase_name,
            "community_cards": [str(c) for c in self.game.community_cards],
            "pots": [
                {"amount": p.amount, "eligible_players": list(p.eligible_players)}
                for p in self.game.pots
            ],
            "current_bet": self.game.current_bet,
            "current_turn": self._current_player_id,
            "hand_in_progress": self.hand_in_progress,
            "game_over": self.game_over,
            "players": [
                {
                    "id": p.id,
                    "username": self.usernames.get(p.id, ""),
                    "chips": p.chips,
                    "status": p.status.value,
                    "current_bet": p.current_bet,
                    "is_dealer": i == dealer_idx,
                    "is_small_blind": num > 0 and i == (dealer_idx + 1) % num,
                    "is_big_blind": num > 0 and i == (dealer_idx + 2) % num,
                }
                for i, p in enumerate(self.game.players)
            ],
        }