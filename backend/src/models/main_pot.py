# Has this been tested and is working properly?: No.
"""
_summary_

This models the "main_pot" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey

# from created files
from base import Base


class MainPot(Base):
    __tablename__ = "main_pot"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    main_pot_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    game_id: Mapped[int] = mapped_column(Integer, ForeignKey("game.id"), nullable=False)

    # Many mainpots -> One game
    game = relationship("Game", back_populates="main_pots")
