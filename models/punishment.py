import enum
from datetime import datetime
from sqlalchemy import BigInteger, Integer, ForeignKey, Enum as SQLEnum, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import Base

class PunishmentType(str, enum.Enum):
    ban = "ban"
    mute = "mute"

class Punishment(Base):
    __tablename__ = "punishments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    type: Mapped[PunishmentType] = mapped_column(SQLEnum(PunishmentType))
    duration: Mapped[int] = mapped_column(Integer, nullable=True) # in seconds, None for permanent
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
