from typing import Optional, List
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from models.chat import Chat, ChatStatus
from repositories.base import BaseRepository
from datetime import datetime, timezone

class ChatRepository(BaseRepository[Chat]):
    def __init__(self, session: AsyncSession):
        super().__init__(Chat, session)

    async def get_active_chat_for_user(self, user_id: int) -> Optional[Chat]:
        query = select(Chat).where(
            and_(
                or_(Chat.user1_id == user_id, Chat.user2_id == user_id),
                Chat.status == ChatStatus.active
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def end_chat(self, chat_id: int) -> Optional[Chat]:
        return await self.update(
            chat_id, 
            status=ChatStatus.ended, 
            ended_at=datetime.now(timezone.utc)
        )
        
    async def get_active_chats(self) -> List[Chat]:
        query = select(Chat).where(Chat.status == ChatStatus.active)
        result = await self.session.execute(query)
        return list(result.scalars().all())
