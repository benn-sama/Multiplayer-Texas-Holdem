# Has this been tested and is working properly?: No.
"""
_summary_

This models the "player" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import text, ARRAY, String, Integer, ForeignKey


# from created files
from base import Base


class Player(Base):
    __tablename__ = "player"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    seat_position: Mapped[int] = mapped_column(Integer)
    current_chips: Mapped[int] = mapped_column(Integer, nullable=False)
    hole_cards: Mapped[list[str]] = mapped_column(ARRAY(String))
    status: Mapped[str] = mapped_column(
        String, nullable=False, server_default=text("'active'")
    )
    final_hand_rank: Mapped[str] = mapped_column(String)
    game_id: Mapped[int] = mapped_column(Integer, ForeignKey("game.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    # Many Players -> One User
    user = relationship("Users", back_populates="players")

    # One player -> many actions by players
    players_actions = relationship("PlayerActions", back_populates="player")

    small_blind_player_id = relationship(
        "Game",
        foreign_keys="Game.small_blind_player_id",
        back_populates="small_blind_player",
    )

    big_blind_player_id = relationship(
        "Game",
        foreign_keys="Game.big_blind_player_id",
        back_populates="big_blind_player",
    )
