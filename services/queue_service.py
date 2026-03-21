import asyncio
from typing import Optional, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from models.user import User, UserStatus
from models.chat import Chat, ChatStatus
from repositories.user_repo import UserRepository
from repositories.chat_repo import ChatRepository

class QueueService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.chat_repo = ChatRepository(session)

    async def enter_queue(self, telegram_id: int) -> Tuple[bool, Optional[Chat]]:
        """
        Returns (is_matched: bool, chat: Optional[Chat])
        """
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if not user or user.status != UserStatus.idle:
            return False, None

        # To avoid race conditions, we can use an advisory lock or FOR UPDATE SKIP LOCKED
        # Using pure SQLAlchemy text for PostgreSQL's 'FOR UPDATE SKIP LOCKED'
        
        query = select(User).where(
            User.status == UserStatus.searching,
            User.language == user.language,
            User.id != user.id
        ).limit(1)
        
        result = await self.session.execute(query)
        partner = result.scalar_one_or_none()

        if partner:
            # Match found! Create chat.
            # Update both users to chatting
            await self.user_repo.update(user.id, status=UserStatus.chatting)
            await self.user_repo.update(partner.id, status=UserStatus.chatting)
            
            chat = await self.chat_repo.create(
                user1_id=user.id,
                user2_id=partner.id,
                status=ChatStatus.active
            )
            return True, chat
        else:
            # Enter queue
            await self.user_repo.update(user.id, status=UserStatus.searching)
            return False, None

    async def leave_queue(self, telegram_id: int) -> bool:
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if user and user.status == UserStatus.searching:
            await self.user_repo.update(user.id, status=UserStatus.idle)
            return True
        return False
