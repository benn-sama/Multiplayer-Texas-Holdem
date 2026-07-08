# Has this been tested and is working properly?: No.
"""
_summary_

This models the "users" table within the database to work with the server.
"created_at" column was ommitted because the database itself will assign a timestamp.
"""

# these are from the frameworks
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, LargeBinary

# these are from created files
from base import Base


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    username: Mapped[str] = mapped_column(String(32), nullable=False)
    password: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    role: Mapped[str] = mapped_column(String(8), nullable=False)

    # One user -> Many players
    players = relationship("Player", back_populates="user")

    # relationship between Friends and User table
    friends = relationship("Friends", foreign_keys="[Friends.user_1]", back_populates="user")
