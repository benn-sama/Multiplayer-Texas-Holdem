# Has this been tested and is working properly?: No.
"""
_summary_

This models the "game_metadata" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey


# from created files
from base import Base


class GameMetadata(Base):
    __tablename__ = "game_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    game_id: Mapped[int] = mapped_column(ForeignKey("game.id"), nullable=False)

    # Many GameMetaData -> One game
    game = relationship("Game", back_populates="meta_data")
