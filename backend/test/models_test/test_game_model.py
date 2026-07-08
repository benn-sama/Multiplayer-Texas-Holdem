from sqlalchemy.inspection import inspect
from sqlalchemy import Integer, String

from models.game import Game


def col(model, name: str):
    mapper = inspect(model)
    assert name in mapper.columns, f"Missing column '{name}' on {model.__name__}"
    return mapper.columns[name]


# Verifies the Game model is mapped to the correct database table.
# This catches issues where the table name is mistyped or changed,
# which would break all ORM queries for this model.
def test_game_tablename():
    assert Game.__tablename__ == "game"


# Ensures all required columns exist on the Game model.
# If a column is accidentally renamed, deleted, or never added,
# this test will fail immediately.
def test_game_columns_exist():
    mapper = inspect(Game)
    expected = {
        "id",
        "community_cards",
        "small_blind_player_id",
        "big_blind_player_id",
        "max_players",
        "status",
    }
    actual = set(mapper.columns.keys())
    assert expected.issubset(actual), f"Game missing columns: {expected - actual}"


# Confirms the primary key is correctly defined.
# This prevents subtle ORM bugs where the table has no primary key,
# which breaks relationships, updates, and deletes.
def test_game_id_primary_key_and_not_null():
    c = col(Game, "id")
    assert c.primary_key is True
    assert c.nullable is False
    assert isinstance(c.type, Integer)


# Verifies community_cards is stored as an ARRAY of strings.
# This ensures we can store multiple card values in a single row
# and that the data type matches how the game logic represents cards.
def test_game_community_cards_array_of_string():
    c = col(Game, "community_cards")

    # Works whether ARRAY came from sqlalchemy or sqlalchemy.dialects.postgresql
    assert c.type.__class__.__name__.upper() == "ARRAY", f"Expected ARRAY, got {c.type}"

    item_type = getattr(c.type, "item_type", None)
    assert item_type is not None, "ARRAY should have item_type"
    assert item_type.__class__.__name__ in ("String", "VARCHAR"), (
        f"Expected ARRAY(String), got ARRAY({item_type})"
    )


# Ensures blind player references are required and stored as integers.
# If these become nullable, the game could start without assigned blinds,
# breaking betting logic.
def test_game_blind_ids_not_null_integers():
    sb = col(Game, "small_blind_player_id")
    bb = col(Game, "big_blind_player_id")

    assert isinstance(sb.type, Integer)
    assert isinstance(bb.type, Integer)
    assert sb.nullable is False
    assert bb.nullable is False


# Confirms max_players is required and has a default value of 9.
# This prevents tables from being created without a player limit,
# which would break seating and validation logic.
def test_game_max_players_not_null_default_9():
    c = col(Game, "max_players")
    assert isinstance(c.type, Integer)
    assert c.nullable is False

    assert c.server_default is not None, (
        "max_players should have server_default=text('9')"
    )
    # server_default is a SQL expression; check its text contains 9
    default_sql = str(c.server_default.arg)
    assert "9" in default_sql, f"Expected default to include 9, got {default_sql}"


# Verifies game status is required and defaults to 'active'.
# This ensures new games always start in a valid state
# without requiring manual status assignment.
def test_game_status_not_null_default_active():
    c = col(Game, "status")
    assert isinstance(c.type, String)
    assert c.nullable is False

    assert c.server_default is not None, (
        "status should have server_default=text('active')"
    )
    default_sql = str(c.server_default.arg)
    # Depending on dialect, might render as active or 'active'
    assert "active" in default_sql.lower(), (
        f"Expected default to include active, got {default_sql}"
    )
