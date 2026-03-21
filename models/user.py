import enum
from datetime import datetime
from sqlalchemy import BigInteger, String, Enum as SQLEnum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from .base import Base

class UserStatus(str, enum.Enum):
    idle = "idle"
    searching = "searching"
    chatting = "chatting"
    banned = "banned"
    muted = "muted"

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    language: Mapped[str] = mapped_column(String(10), default="en")
    status: Mapped[UserStatus] = mapped_column(SQLEnum(UserStatus), default=UserStatus.idle)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
