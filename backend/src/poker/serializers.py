from .card import Card
from .pot import Pot
from .poker_player import PokerPlayer, PlayerStatus
from .poker_game import PokerGame
from .betting import PlayerAction
from .schemas import (
    CardSchema,
    PlayerView,
    PlayerStatusSchema,
    PotSchema,
    TurnInfo,
    GameStateResponse,
    GamePhaseSchema,
)


def serialize_card(card: Card) -> CardSchema:
    return CardSchema(
        rank=card.rank.display_name,
        suit=card.suit.value,
        rank_value=card.rank.value,
    )


def serialize_player(
    player: PokerPlayer,
    game: PokerGame,
    requesting_player_id: int | None = None,
) -> PlayerView:
    num = len(game.players)
    is_dealer = game.players[game.dealer_index % num].id == player.id
    is_sb = game.players[(game.dealer_index + 1) % num].id == player.id
    is_bb = game.players[(game.dealer_index + 2) % num].id == player.id

    hole_cards = None
    if requesting_player_id == player.id:
        hole_cards = [serialize_card(c) for c in player.hole_cards]

    return PlayerView(
        id=player.id,
        username=f"Player {player.id}",  # swap in real usernames when you have them
        seat_position=player.seat_position,
        chips=player.chips,
        current_bet=player.current_bet,
        status=PlayerStatusSchema(player.status.value),
        is_dealer=is_dealer,
        is_small_blind=is_sb,
        is_big_blind=is_bb,
        hole_cards=hole_cards,
    )


def serialize_pot(pot: Pot) -> PotSchema:
    return PotSchema(
        amount=pot.amount,
        eligible_player_ids=list(pot.eligible_players),
    )


def serialize_game_state(
    game: PokerGame,
    room_id: str,
    requesting_player_id: int | None = None,
) -> GameStateResponse:
    phase_map = {
        "PreFlop": GamePhaseSchema.PRE_FLOP,
        "Flop": GamePhaseSchema.FLOP,
        "Turn": GamePhaseSchema.TURN,
        "River": GamePhaseSchema.RIVER,
        "Showdown": GamePhaseSchema.SHOWDOWN,
    }
    phase = phase_map.get(type(game._phase).__name__, GamePhaseSchema.WAITING)

    return GameStateResponse(
        room_id=room_id,
        phase=phase,
        community_cards=[serialize_card(c) for c in game.community_cards],
        pots=[serialize_pot(p) for p in game.pots],
        current_bet=game.current_bet,
        players=[serialize_player(p, game, requesting_player_id) for p in game.players],
    )
