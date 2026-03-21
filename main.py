import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config.config import settings
from config.logger import logger
from middlewares import DatabaseMiddleware, UserMiddleware, ThrottlingMiddleware
from handlers import user_router, chat_router, admin_router

async def on_startup(bot: Bot):
    logger.info("Bot is starting...")
    from models.database import engine
    from models.base import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def on_shutdown(bot: Bot):
    logger.info("Bot is shutting down...")

async def main():
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    dp = Dispatcher()
    
    # Global Middlewares
    dp.update.outer_middleware(DatabaseMiddleware())
    dp.message.middleware(UserMiddleware())
    dp.callback_query.middleware(UserMiddleware())
    dp.message.middleware(ThrottlingMiddleware(limit=1.0))

    # Routers
    dp.include_router(admin_router)
    dp.include_router(user_router)
    dp.include_router(chat_router)

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    logger.info("Starting polling...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped by user.")
