from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from models.user import User, UserStatus
from repositories.user_repo import UserRepository

class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = UserRepository(session)

    async def get_or_create_user(self, telegram_id: int, language_code: str = "en") -> User:
        user = await self.repo.get_by_telegram_id(telegram_id)
        if not user:
            # basic language detection
            lang = "ru" if language_code and language_code.startswith("ru") else "en"
            user = await self.repo.create(telegram_id=telegram_id, language=lang)
        return user

    async def set_language(self, telegram_id: int, language: str) -> Optional[User]:
        user = await self.repo.get_by_telegram_id(telegram_id)
        if user:
            return await self.repo.update(user.id, language=language)
        return None

    async def update_status(self, telegram_id: int, status: UserStatus) -> Optional[User]:
        user = await self.repo.get_by_telegram_id(telegram_id)
        if user:
            return await self.repo.set_status(user.id, status)
        return None
