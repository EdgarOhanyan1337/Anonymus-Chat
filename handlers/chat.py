from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from services.chat_service import ChatService
from services.user_service import UserService
from services.admin_service import AdminService
from models.user import User, UserStatus
from utils.i18n import t

router = Router()
router.message.filter(F.chat.type == "private")

def get_post_chat_kb(lang: str, chat_id: int):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text=t("btn_report", lang=lang), callback_data=f"report_{chat_id}"))
    builder.add(InlineKeyboardButton(text=t("btn_new_chat", lang=lang), callback_data="new_chat"))
    builder.adjust(1)
    return builder.as_markup()

@router.message(Command("exit"))
async def exit_chat(message: Message, user: User, lang: str, session):
    chat_service = ChatService(session)
    user_service = UserService(session)
    
    if user.status == UserStatus.searching:
        await user_service.update_status(user.telegram_id, UserStatus.idle)
        await message.answer(t("chat_ended", lang=lang))
        return

    if user.status == UserStatus.chatting:
        chat = await chat_service.exit_chat(user.id)
        if chat:
            await message.answer_photo(
                photo=FSInputFile("assets/chat_end.jpg"),
                caption=t("chat_ended", lang=lang),
                reply_markup=get_post_chat_kb(lang, chat.id)
            )
            
            partner_id = chat.user1_id if chat.user2_id == user.id else chat.user2_id
            partner = await user_service.repo.get_by_id(partner_id)
            if partner:
                await message.bot.send_photo(
                    chat_id=partner.telegram_id,
                    photo=FSInputFile("assets/chat_end.jpg"),
                    caption=t("chat_ended", lang=partner.language),
                    reply_markup=get_post_chat_kb(partner.language, chat.id)
                )

@router.callback_query(F.data.startswith("report_"))
async def report_user(callback: CallbackQuery, user: User, lang: str, session):
    chat_id = int(callback.data.split("_")[1])
    
    chat_service = ChatService(session)
    admin_service = AdminService(session)
    chat = await chat_service.chat_repo.get_by_id(chat_id)
    
    if not chat:
        await callback.answer()
        return
        
    reported_user_id = chat.user1_id if chat.user2_id == user.id else chat.user2_id
    await admin_service.submit_report(chat.id, user.id, reported_user_id)
    
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer(t("report_submitted", lang=lang), show_alert=True)

@router.callback_query(F.data == "new_chat")
async def new_chat_callback(callback: CallbackQuery, user: User, lang: str):
    await callback.message.delete()
    msg = callback.message
    msg.text = t("btn_start_chat", lang=lang)
    msg.from_user = callback.from_user
    
    await callback.answer()
    from handlers.user import get_main_menu_kb
    await msg.answer(t("main_menu", lang=lang), reply_markup=get_main_menu_kb(lang))


@router.message(F.text & ~F.text.startswith("/"))
async def relay_text(message: Message, user: User, session):
    if user.status != UserStatus.chatting:
        return
        
    chat_service = ChatService(session)
    chat = await chat_service.get_active_chat(user.id)
    if not chat:
        return
        
    partner_id = chat.user1_id if chat.user2_id == user.id else chat.user2_id
    partner = await UserService(session).repo.get_by_id(partner_id)
    
    await chat_service.save_message(chat.id, user.id, "text", message.text)
    
    if partner:
        await message.bot.send_message(chat_id=partner.telegram_id, text=message.text)


@router.message(F.photo)
async def relay_photo(message: Message, user: User, session):
    if user.status != UserStatus.chatting:
        return
        
    chat_service = ChatService(session)
    chat = await chat_service.get_active_chat(user.id)
    if not chat:
        return
        
    partner_id = chat.user1_id if chat.user2_id == user.id else chat.user2_id
    partner = await UserService(session).repo.get_by_id(partner_id)
    
    photo_id = message.photo[-1].file_id
    await chat_service.save_message(chat.id, user.id, "photo", photo_id)
    
    if partner:
        await message.bot.send_photo(chat_id=partner.telegram_id, photo=photo_id, caption=message.caption)


@router.message(F.sticker)
async def relay_sticker(message: Message, user: User, session):
    if user.status != UserStatus.chatting:
        return
        
    chat_service = ChatService(session)
    chat = await chat_service.get_active_chat(user.id)
    if not chat:
        return
        
    partner_id = chat.user1_id if chat.user2_id == user.id else chat.user2_id
    partner = await UserService(session).repo.get_by_id(partner_id)
    
    sticker_id = message.sticker.file_id
    await chat_service.save_message(chat.id, user.id, "sticker", sticker_id)
    
    if partner:
        await message.bot.send_sticker(chat_id=partner.telegram_id, sticker=sticker_id)
