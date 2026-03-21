from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TgUser, Message, CallbackQuery
from services.user_service import UserService
from services.admin_service import AdminService
from models.user import UserStatus
from utils.i18n import t

class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        tg_user: TgUser = data.get("event_from_user")
        if not tg_user:
            return await handler(event, data)

        session = data["session"]
        user_service = UserService(session)
        admin_service = AdminService(session)

        # Get or create user in DB
        user = await user_service.get_or_create_user(
            telegram_id=tg_user.id,
            language_code=tg_user.language_code
        )

        data["user"] = user
        data["lang"] = user.language

        # Check protections
        active_ban = await admin_service.punishment_repo.get_active_ban(user.id)
        if active_ban:
            # User is banned
            if isinstance(event, Message):
                await event.answer(t("banned_message", lang=user.language))
            elif isinstance(event, CallbackQuery):
                await event.answer(t("banned_message", lang=user.language), show_alert=True)
            return

        active_mute = await admin_service.punishment_repo.get_active_mute(user.id)
        if active_mute:
            data["is_muted"] = True
            
            # If they try to start chat while muted
            if isinstance(event, Message) and event.text in [t("btn_start_chat", lang="en"), t("btn_start_chat", lang="ru")]:
                import math
                import datetime
                duration = math.ceil((active_mute.expires_at - datetime.datetime.now(datetime.timezone.utc)).total_seconds() / 60)
                await event.answer(t("muted_message", lang=user.language, duration=duration))
                return

        return await handler(event, data)
