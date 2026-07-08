# Has this been tested and is working properly?: No.
"""
_summary_

This models the "game" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey

# from created files
from base import Base


class BettingRounds(Base):
    __tablename__ = "betting_rounds"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    game_id: Mapped[int] = mapped_column(Integer, ForeignKey("game.id"), nullable=False)
    round_type: Mapped[str] = mapped_column(String, nullable=False)
    pot_amount: Mapped[int] = mapped_column(Integer)

    # Many betting rounds -> One game
    game = relationship("Game", back_populates="betting_rounds")

    # One betting round -> Many players actions(fold, bet, call)
    player_actions = relationship("PlayerActions", back_populates="betting_rounds")

    # One BettingRounds -> one/many BettingRoundsMetaData
    betting_rounds_metadata = relationship(
        "BettingRoundsMetadata", back_populates="betting_rounds"
    )
