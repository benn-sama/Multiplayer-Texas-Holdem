from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import text, ARRAY, String, Integer, ForeignKey, Boolean

from base import Base


class Friends(Base):
    __tablename__ = "friends"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, nullable=False)
    user_1: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    user_2: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    friend_confirmation: Mapped[bool] = mapped_column(Boolean, nullable=False)

    # relationship between Friends and User table
    user = relationship("Users", foreign_keys=[user_1], back_populates="friends")
