import os
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from services.queue_service import QueueService
from services.user_service import UserService
from models.user import UserStatus, User
from utils.i18n import t

router = Router()
router.message.filter(F.chat.type == "private")

def get_language_kb():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"))
    builder.add(InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"))
    return builder.as_markup()

def get_main_menu_kb(lang: str):
    builder = ReplyKeyboardBuilder()
    builder.button(text=t("btn_start_chat", lang=lang))
    builder.button(text=t("btn_help", lang=lang))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

@router.message(CommandStart())
async def start_handler(message: Message, user: User, lang: str):
    if user.status == UserStatus.banned:
        return
        
    await message.answer_photo(
        photo=FSInputFile("assets/welcome.jpg"),
        caption=t("start_message", lang=lang),
        reply_markup=get_language_kb()
    )

@router.callback_query(F.data.startswith("lang_"))
async def language_selection(callback: CallbackQuery, user: User, session):
    lang_code = callback.data.split("_")[1]
    
    user_service = UserService(session)
    await user_service.set_language(user.telegram_id, lang_code)
    
    await callback.message.delete()
    await callback.message.answer(
        t("main_menu", lang=lang_code),
        reply_markup=get_main_menu_kb(lang_code)
    )

@router.message(F.text.in_(["▶️ Start Chat", "▶️ Начать чат"]))
async def start_chat(message: Message, user: User, lang: str, session, is_muted: bool = False):
    if is_muted:
        return
        
    if user.status == UserStatus.searching:
        await message.answer(t("in_queue_already", lang=lang))
        return

    if user.status == UserStatus.chatting:
        await message.answer(t("in_queue_already", lang=lang))
        return

    await message.answer(t("searching", lang=lang))
    
    queue_service = QueueService(session)
    is_matched, chat = await queue_service.enter_queue(user.telegram_id)
    
    if is_matched and chat:
        await message.answer(t("partner_found", lang=lang))
        partner_id = chat.user1_id if chat.user2_id == user.id else chat.user2_id
        partner = await UserService(session).repo.get_by_id(partner_id)
        if partner:
            await message.bot.send_message(
                chat_id=partner.telegram_id,
                text=t("partner_found", lang=partner.language)
            )

@router.message(F.text.in_(["ℹ️ Help", "ℹ️ Помощь"]))
async def help_handler(message: Message, lang: str):
    await message.answer(t("help_text", lang=lang))
