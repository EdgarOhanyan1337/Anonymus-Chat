from typing import Optional, List
from datetime import datetime, timezone
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from models.punishment import Punishment, PunishmentType
from repositories.base import BaseRepository

class PunishmentRepository(BaseRepository[Punishment]):
    def __init__(self, session: AsyncSession):
        super().__init__(Punishment, session)

    async def get_active_punishments(self, user_id: int) -> List[Punishment]:
        # Using string comparison for SQLite safety, ideally this would use proper timezone handling
        query = select(Punishment).where(
            and_(
                Punishment.user_id == user_id,
                or_(Punishment.expires_at == None, Punishment.expires_at > datetime.now(timezone.utc))
            )
        ).order_by(Punishment.created_at.desc())
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
        
    async def get_active_ban(self, user_id: int) -> Optional[Punishment]:
        punishments = await self.get_active_punishments(user_id)
        for p in punishments:
            if p.type == PunishmentType.ban:
                return p
        return None

    async def get_active_mute(self, user_id: int) -> Optional[Punishment]:
        punishments = await self.get_active_punishments(user_id)
        for p in punishments:
            if p.type == PunishmentType.mute:
                return p
        return None
