from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional
from poker.betting import PlayerAction


class CardSchema(BaseModel):
    rank: str
    suit: str
    rank_value: int


class PlayerStatusSchema(str, Enum):
    ACTIVE = "active"
    FOLDED = "folded"
    ALL_IN = "all_in"


class PlayerView(BaseModel):
    id: int
    username: str
    seat_position: int
    chips: int
    current_bet: int
    status: PlayerStatusSchema
    is_dealer: bool
    is_small_blind: bool
    is_big_blind: bool
    hole_cards: Optional[list[CardSchema]] = None


class PotSchema(BaseModel):
    amount: int
    eligible_player_ids: list[int]


class TurnInfo(BaseModel):
    player_id: int
    valid_actions: list[PlayerAction]
    min_raise: int
    call_amount: int


class GamePhaseSchema(str, Enum):
    WAITING = "waiting"
    PRE_FLOP = "pre_flop"
    FLOP = "flop"
    TURN = "turn"
    RIVER = "river"
    SHOWDOWN = "showdown"


class GameStateResponse(BaseModel):
    room_id: str
    phase: GamePhaseSchema
    community_cards: list[CardSchema]
    pots: list[PotSchema]
    current_bet: int
    players: list[PlayerView]
    turn: Optional[TurnInfo] = None


class JoinMessage(BaseModel):
    id: int
    username: str = Field(min_length=1, max_length=32)


class NewHandMessage(BaseModel):
    room_id: str


class PlayerActionMessage(BaseModel):
    room_id: str
    player_id: int
    action: PlayerAction
    amount: int = Field(default=0, ge=0)
