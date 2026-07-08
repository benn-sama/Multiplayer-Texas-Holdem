# Has this been tested and is working properly?: No.
"""
_summary_

This models the "game_table" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey


# from created files
from base import Base


class GameTable(Base):
    __tablename__ = "game_table"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    min_buy_in: Mapped[int] = mapped_column(Integer, nullable=False)
    max_buy_in: Mapped[int] = mapped_column(Integer, nullable=False)
    small_blind_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    big_blind_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    # Added this again for data integrity and to ensure that SQLALchemy joins the tables
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"), nullable=False)

    # Many Game_tables -> one game
    game = relationship("Game", back_populates="game_tables")

    # One GameTable -> One/Mant GameTableMetaData
    meta_data = relationship("GameTableMetadata", back_populates="game_table")
