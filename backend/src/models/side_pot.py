# Has this been tested and is working properly?: No.
"""
_summary_

This models the "side_pot" table within the database to work with the server.
"""
# from frameworks

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ARRAY, ForeignKey

from base import Base


class SidePot(Base):
    __tablename__ = "side_pot"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    pot_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    eligible_player_ids: Mapped[list[int]] = mapped_column(ARRAY(Integer))
    winner_id: Mapped[int] = mapped_column(Integer)
    # Added the ForeignKey for data integrity
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"), nullable=False)

    # Many SidePots -> One game
    game = relationship("Game", back_populates="side_pots")
