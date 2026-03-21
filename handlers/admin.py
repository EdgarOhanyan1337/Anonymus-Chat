from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from services.admin_service import AdminService
from services.chat_service import ChatService
from config.config import settings

router = Router()

def get_admin_main_kb():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📄 Reports", callback_data="admin_reports_1"))
    return builder.as_markup()

def get_report_kb(report_id: int):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🔨 Ban", callback_data=f"admin_action_{report_id}_ban"))
    builder.add(InlineKeyboardButton(text="⏳ Mute 1hr", callback_data=f"admin_action_{report_id}_mute_60"))
    builder.add(InlineKeyboardButton(text="❌ Ignore", callback_data=f"admin_action_{report_id}_ignore"))
    builder.adjust(1)
    return builder.as_markup()

@router.message(Command("admin_panel"))
async def admin_panel(message: Message):
    args = message.text.split()
    if len(args) < 2 or args[1] != settings.admin_password:
        return
        
    await message.answer_photo(
        photo=FSInputFile("assets/admin.jpg"),
        caption="Welcome to Admin Panel",
        reply_markup=get_admin_main_kb()
    )

@router.callback_query(F.data.startswith("admin_reports_"))
async def admin_reports_list(callback: CallbackQuery, session):
    page = int(callback.data.split("_")[2])
    admin_service = AdminService(session)
    
    reports, total = await admin_service.get_pending_reports(page=page, page_size=5)
    
    if not reports:
        await callback.message.edit_caption(caption="No pending reports.", reply_markup=get_admin_main_kb())
        return
        
    text = "Pending Reports:\n\n"
    builder = InlineKeyboardBuilder()
    
    for r in reports:
        text += f"ID: {r.id} | Chat: {r.chat_id} | Reporter UI: {r.reporter_id}\n"
        builder.add(InlineKeyboardButton(text=f"View #{r.id}", callback_data=f"admin_view_{r.id}"))
    
    builder.adjust(1)
    
    import math
    total_pages = math.ceil(total / 5)
    if total_pages > 1:
        row = []
        if page > 1:
            row.append(InlineKeyboardButton(text="⬅️", callback_data=f"admin_reports_{page-1}"))
        if page < total_pages:
            row.append(InlineKeyboardButton(text="➡️", callback_data=f"admin_reports_{page+1}"))
        builder.row(*row)
            
    await callback.message.edit_caption(caption=text, reply_markup=builder.as_markup())

@router.callback_query(F.data.startswith("admin_view_"))
async def admin_view_report(callback: CallbackQuery, session):
    report_id = int(callback.data.split("_")[2])
    
    admin_service = AdminService(session)
    chat_service = ChatService(session)
    
    report = await admin_service.get_report_details(report_id)
    if not report:
        await callback.answer("Report not found.")
        return
        
    messages = await chat_service.message_repo.get_chat_messages(report.chat_id)
    
    text = f"Report #{report.id}\nChat #{report.chat_id}\nReporter: {report.reporter_id}\nReported: {report.reported_user_id}\n\nChat History:\n"
    
    for m in messages[-20:]:
        sender_label = "Reporter" if m.sender_id == report.reporter_id else "Reported"
        text += f"[{m.created_at.strftime('%H:%M:%S')}] {sender_label} ({m.type}): {m.content[:50]}\n"
        
    if len(text) > 4000:
        text = text[:4000] + "..."
        
    builder = get_report_kb(report.id)
    await callback.message.delete()
    await callback.message.answer(text, reply_markup=builder)

@router.callback_query(F.data.startswith("admin_action_"))
async def admin_action(callback: CallbackQuery, session):
    parts = callback.data.split("_")
    report_id = int(parts[2])
    action = parts[3]
    duration = int(parts[4]) if len(parts) > 4 else None
    
    admin_service = AdminService(session)
    success = await admin_service.resolve_report(report_id, action, duration)
    
    if success:
        await callback.message.edit_text(callback.message.text + f"\n\n=> Action taken: {action} {duration if duration else ''}")
        await callback.answer("Action applied.")
    else:
        await callback.answer("Failed to apply action.")
