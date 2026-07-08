# Has this been tested and is working properly?: No.
"""
_summary_

This models the "game_table_metadata" table within the database to work with the server.
"""

# from frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, text, ForeignKey


# from created files
from base import Base


class GameTableMetadata(Base):
    __tablename__ = "game_table_metadata"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    status: Mapped[str] = mapped_column(String, server_default=text("'waiting'"))
    round: Mapped[int] = mapped_column(Integer)
    # Added the foreignkey
    game_table_id: Mapped[int] = mapped_column(
        ForeignKey("game_table.id"), nullable=False
    )

    # Many GameTableMetaData -> One GameTable
    game_table = relationship("GameTable", back_populates="meta_data")
