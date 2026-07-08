# Has this been tested and is working properly?: No.
"""
_summary_

This models the "game" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import text, ARRAY, String, Integer, ForeignKey


# from created files
from base import Base


class Game(Base):
    __tablename__ = "game"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    community_cards: Mapped[list[str]] = mapped_column(ARRAY(String(8)))
    # Refrences what players are in position to be the big blind / small blind
    small_blind_player_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("player.id"), nullable=False
    )
    big_blind_player_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("player.id"), nullable=False
    )
    max_players: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("9")
    )
    status: Mapped[str] = mapped_column(
        String, nullable=False, server_default=text("'active'")
    )

    # One game -> one player that is the small blind
    small_blind_player = relationship(
        "Player",
        foreign_keys=[small_blind_player_id],
        back_populates="small_blind_player_id",
    )

    # One game -> one player that is the big blind
    big_blind_player = relationship(
        "Player",
        foreign_keys=[big_blind_player_id],
        back_populates="big_blind_player_id",
    )

    # One game -> many betting rounds
    betting_rounds = relationship("BettingRounds", back_populates="game")

    # One game -> many main pots
    main_pots = relationship("MainPot", back_populates="game")

    # One game -> many side pots
    side_pots = relationship("SidePot", back_populates="game")

    # One game -> many gametables
    game_tables = relationship("GameTable", back_populates="game")

    # One game -> One / many MetaGameData
    meta_data = relationship("GameMetadata", back_populates="game")
