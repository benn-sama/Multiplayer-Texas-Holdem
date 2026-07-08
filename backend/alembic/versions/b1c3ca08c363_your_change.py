"""your change

Revision ID: b1c3ca08c363
Revises:
Create Date: 2026-01-26 15:38:44.731276
"""

from alembic import op  # type: ignore
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "b1c3ca08c363"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # 1) users (must exist before player references it)
    op.create_table(
        "users",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("username", sa.VARCHAR(), nullable=False),
        sa.Column("password", postgresql.BYTEA(), nullable=False),
        sa.Column("role", sa.VARCHAR(), nullable=False),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.UniqueConstraint("username", name=op.f("users_username_key")),
    )

    # 2) game (create without player FKs first to avoid circular create)
    op.create_table(
        "game",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("community_cards", postgresql.ARRAY(sa.VARCHAR()), nullable=True),
        sa.Column("small_blind_player_id", sa.INTEGER(), nullable=False),
        sa.Column("big_blind_player_id", sa.INTEGER(), nullable=False),
        sa.Column("max_players", sa.INTEGER(), server_default=sa.text("9"), nullable=False),
        sa.Column(
            "status",
            sa.VARCHAR(),
            server_default=sa.text("'active'::character varying"),
            nullable=False,
        ),
    )

    # 3) player (FK -> users now, FK -> game later)
    op.create_table(
        "player",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("seat_position", sa.INTEGER(), nullable=True),
        sa.Column("current_chips", sa.INTEGER(), nullable=False),
        sa.Column("hole_cards", postgresql.ARRAY(sa.VARCHAR()), nullable=True),
        sa.Column(
            "status",
            sa.VARCHAR(),
            server_default=sa.text("'active'::character varying"),
            nullable=False,
        ),
        sa.Column("final_hand_rank", sa.VARCHAR(), nullable=True),
        sa.Column("game_id", sa.INTEGER(), nullable=False),
        sa.Column("user_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_player_user"),
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
    )
    op.create_index(op.f("idx_player_user_id"), "player", ["user_id"], unique=False)
    op.create_index(op.f("idx_player_game_id"), "player", ["game_id"], unique=False)

    # 4) add the circular FKs AFTER both tables exist
    op.create_foreign_key(
        op.f("fk_player_game"),
        source_table="player",
        referent_table="game",
        local_cols=["game_id"],
        remote_cols=["id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )

    op.create_foreign_key(
        op.f("fk_game_small_blind_player"),
        source_table="game",
        referent_table="player",
        local_cols=["small_blind_player_id"],
        remote_cols=["id"],
        onupdate="CASCADE",
        ondelete="RESTRICT",
    )

    op.create_foreign_key(
        op.f("fk_game_big_blind_player"),
        source_table="game",
        referent_table="player",
        local_cols=["big_blind_player_id"],
        remote_cols=["id"],
        onupdate="CASCADE",
        ondelete="RESTRICT",
    )

    # 5) side_pot (depends on game)
    op.create_table(
        "side_pot",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("pot_amount", sa.INTEGER(), nullable=False),
        sa.Column("eligible_player_ids", postgresql.ARRAY(sa.INTEGER()), nullable=True),
        sa.Column("winner_id", sa.INTEGER(), nullable=True),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("game_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["game_id"],
            ["game.id"],
            name=op.f("fk_side_pot_game"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
    )
    op.create_index(op.f("idx_side_pot_game_id"), "side_pot", ["game_id"], unique=False)

    # 6) betting_rounds (depends on game)
    op.create_table(
        "betting_rounds",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("game_id", sa.INTEGER(), nullable=False),
        sa.Column("round_type", sa.VARCHAR(), nullable=False),
        sa.Column("pot_amount", sa.INTEGER(), nullable=True),
        sa.ForeignKeyConstraint(
            ["game_id"],
            ["game.id"],
            name=op.f("fk_betting_rounds_game"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
    )
    op.create_index(op.f("idx_betting_rounds_game_id"), "betting_rounds", ["game_id"], unique=False)

    # 7) game_metadata (depends on game)
    op.create_table(
        "game_metadata",
        sa.Column("game_id", sa.INTEGER(), nullable=False),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("completed_at", postgresql.TIMESTAMP(), nullable=True),
        sa.ForeignKeyConstraint(
            ["game_id"],
            ["game.id"],
            name=op.f("fk_game_metadata_game"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("game_id", name=op.f("game_metadata_pkey")),
    )

    # 8) main_pot (depends on game)
    op.create_table(
        "main_pot",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("main_pot_amount", sa.INTEGER(), nullable=False),
        sa.Column("game_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["game_id"],
            ["game.id"],
            name=op.f("fk_main_pot_game"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("game_id", name=op.f("main_pot_game_id_key")),
    )
    op.create_index(op.f("idx_main_pot_game_id"), "main_pot", ["game_id"], unique=False)

    # 9) game_table (depends on game)
    op.create_table(
        "game_table",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("name", sa.VARCHAR(), nullable=False),
        sa.Column("min_buy_in", sa.INTEGER(), nullable=False),
        sa.Column("max_buy_in", sa.INTEGER(), nullable=False),
        sa.Column("small_blind_amount", sa.INTEGER(), nullable=False),
        sa.Column("big_blind_amount", sa.INTEGER(), nullable=False),
        sa.Column("game_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["game_id"],
            ["game.id"],
            name=op.f("fk_game_table_game"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
    )
    op.create_index(op.f("idx_game_table_game_id"), "game_table", ["game_id"], unique=False)

    # 10) player_actions (depends on betting_rounds + player)
    op.create_table(
        "player_actions",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column("action_type", sa.VARCHAR(), nullable=False),
        sa.Column("amount", sa.INTEGER(), server_default=sa.text("0"), nullable=False),
        sa.Column("chips_after_action", sa.INTEGER(), nullable=False),
        sa.Column("action_order", sa.INTEGER(), nullable=False),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("betting_round_id", sa.INTEGER(), nullable=False),
        sa.Column("game_player_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["betting_round_id"],
            ["betting_rounds.id"],
            name=op.f("fk_player_actions_betting_round"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["game_player_id"],
            ["player.id"],
            name=op.f("fk_player_actions_player"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
    )
    op.create_index(op.f("idx_player_actions_player"), "player_actions", ["game_player_id"], unique=False)
    op.create_index(op.f("idx_player_actions_betting_round"), "player_actions", ["betting_round_id"], unique=False)

    # 11) game_table_metadata (depends on game_table)
    op.create_table(
        "game_table_metadata",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column(
            "status",
            sa.VARCHAR(),
            server_default=sa.text("'waiting'::character varying"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            postgresql.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("round", sa.INTEGER(), nullable=True),
        sa.Column("game_table_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["game_table_id"],
            ["game_table.id"],
            name=op.f("fk_game_table_metadata_table"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint("game_table_id", name=op.f("game_table_metadata_game_table_id_key")),
    )
    op.create_index(
        op.f("idx_game_table_metadata_game_table"),
        "game_table_metadata",
        ["game_table_id"],
        unique=False,
    )

    # 12) betting_rounds_metadata (depends on betting_rounds)
    op.create_table(
        "betting_rounds_metadata",
        sa.Column("id", sa.INTEGER(), primary_key=True, nullable=False),
        sa.Column(
            "started_at",
            postgresql.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("completed_at", postgresql.TIMESTAMP(), nullable=True),
        sa.Column("betting_rounds_id", sa.INTEGER(), nullable=False),
        sa.ForeignKeyConstraint(
            ["betting_rounds_id"],
            ["betting_rounds.id"],
            name=op.f("fk_betting_rounds_metadata_round"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "betting_rounds_id",
            name=op.f("betting_rounds_metadata_betting_rounds_id_key"),
        ),
    )
    op.create_index(
        op.f("idx_betting_rounds_metadata_round"),
        "betting_rounds_metadata",
        ["betting_rounds_id"],
        unique=False,
    )


def downgrade():
    # Drop in reverse dependency order

    op.drop_index(op.f("idx_betting_rounds_metadata_round"), table_name="betting_rounds_metadata")
    op.drop_table("betting_rounds_metadata")

    op.drop_index(op.f("idx_game_table_metadata_game_table"), table_name="game_table_metadata")
    op.drop_table("game_table_metadata")

    op.drop_index(op.f("idx_player_actions_betting_round"), table_name="player_actions")
    op.drop_index(op.f("idx_player_actions_player"), table_name="player_actions")
    op.drop_table("player_actions")

    op.drop_index(op.f("idx_game_table_game_id"), table_name="game_table")
    op.drop_table("game_table")

    op.drop_index(op.f("idx_main_pot_game_id"), table_name="main_pot")
    op.drop_table("main_pot")

    op.drop_table("game_metadata")

    op.drop_index(op.f("idx_betting_rounds_game_id"), table_name="betting_rounds")
    op.drop_table("betting_rounds")

    # Drop the circular FKs explicitly before dropping tables (safe)
    op.drop_constraint(op.f("fk_game_big_blind_player"), "game", type_="foreignkey")
    op.drop_constraint(op.f("fk_game_small_blind_player"), "game", type_="foreignkey")
    op.drop_constraint(op.f("fk_player_game"), "player", type_="foreignkey")

    op.drop_index(op.f("idx_player_game_id"), table_name="player")
    op.drop_index(op.f("idx_player_user_id"), table_name="player")
    op.drop_table("player")

    op.drop_table("game")

    op.drop_table("users")
