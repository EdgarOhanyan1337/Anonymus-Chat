from typing import List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.message import Message
from repositories.base import BaseRepository

class MessageRepository(BaseRepository[Message]):
    def __init__(self, session: AsyncSession):
        super().__init__(Message, session)

    async def get_chat_messages(self, chat_id: int) -> List[Message]:
        query = select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at)
        result = await self.session.execute(query)
        return list(result.scalars().all())
