# Has this been tested and is working properly?: No.
"""
_summary_

This models the "betting_rounds_metadata" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey

# from created files
from base import Base


class BettingRoundsMetadata(Base):
    __tablename__ = "betting_rounds_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    # Added to join tables
    betting_rounds_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("betting_rounds.id"), nullable=False
    )

    # Many BettingRoundMetaData -> One BettingRound

    betting_rounds = relationship(
        "BettingRounds", back_populates="betting_rounds_metadata"
    )
