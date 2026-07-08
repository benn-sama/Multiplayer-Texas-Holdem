# Has this been tested and is working properly?: No.
"""
_summary_

This models the "player_actions" table within the database to work with the server.
"""

from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, DateTime, ForeignKey, func

from base import Base


class PlayerActions(Base):
    __tablename__ = "player_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    action_type: Mapped[str] = mapped_column(String, nullable=False)
    amount: Mapped[int] = mapped_column(Integer, nullable=False)
    chips_after_action: Mapped[int] = mapped_column(Integer, nullable=False)
    action_order: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), server_default=func.now(), nullable=False
    )
    betting_round_id: Mapped[int] = mapped_column(
        ForeignKey("betting_rounds.id"), nullable=False
    )
    game_player_id: Mapped[int] = mapped_column(ForeignKey("player.id"), nullable=False)

    # Many PlayersActions -> One Betting Round
    betting_rounds = relationship("BettingRounds", back_populates="player_actions")

    # Many PlayersActions -> One Player
    player = relationship("Player", back_populates="players_actions")
