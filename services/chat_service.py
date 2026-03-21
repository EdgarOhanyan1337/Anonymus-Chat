from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from models.chat import Chat
from models.user import User, UserStatus
from models.message import Message
from repositories.chat_repo import ChatRepository
from repositories.user_repo import UserRepository
from repositories.message_repo import MessageRepository

class ChatService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.chat_repo = ChatRepository(session)
        self.user_repo = UserRepository(session)
        self.message_repo = MessageRepository(session)

    async def get_active_chat(self, user_internal_id: int) -> Optional[Chat]:
        return await self.chat_repo.get_active_chat_for_user(user_internal_id)

    async def exit_chat(self, user_internal_id: int) -> Optional[Chat]:
        chat = await self.get_active_chat(user_internal_id)
        if chat:
            await self.chat_repo.end_chat(chat.id)
            await self.user_repo.update(chat.user1_id, status=UserStatus.idle)
            await self.user_repo.update(chat.user2_id, status=UserStatus.idle)
            return chat
        return None

    async def save_message(self, chat_id: int, sender_id: int, msg_type: str, content: str) -> Message:
        return await self.message_repo.create(
            chat_id=chat_id,
            sender_id=sender_id,
            type=msg_type,
            content=content
        )
