from tg.util_funs import *
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from tg.tg_bot_navigation_main import start
from tg.keyboards import back_keyboard, after_form_keyboard
from tg import tg_manager_chat_handlers
from db import consult_db
DATE, INN, FIO = range(3)



async def start_form_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data.clear()

    # удаляем сообщение с кнопкой
    message = update.effective_message
    if message:
        await message.delete()

    # отправляем первый вопрос новым сообщением
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Введите дату (ДД.ММ.ГГГГ):",
        reply_markup=back_keyboard()
    )
    return DATE

async def process_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    is_valid_date, text_result = validate_date(text)

    if not is_valid_date:
        await update.effective_message.reply_text(
            text= text_result,
            reply_markup= back_keyboard()
        )
        return DATE

    context.user_data["date"] = text
    await update.effective_message.reply_text(
        "Введите ИНН организации:",
        reply_markup=back_keyboard()
    )
    return INN

async def process_inn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    is_valid = validate_inn(text)

    if is_valid != "complete":
        await update.effective_message.reply_text(
            text= is_valid,
            reply_markup=back_keyboard()
        )
        return INN

    context.user_data["inn"] = text
    await update.effective_message.reply_text(
        "Введите ФИО:",
        reply_markup=back_keyboard()
    )
    return FIO

async def process_fio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if not validate_fio(text):
        await update.effective_message.reply_text(
            "❌ ФИО должно содержать несколько слов.",
            reply_markup=back_keyboard()
        )
        return FIO

    context.user_data["fio"] = text

    await consult_db.add_user(user_id= update.effective_user.id,
                              check_date= context.user_data["date"],
                              inn= context.user_data["inn"],
                              name= context.user_data["fio"])

    # здесь при необходимости: сохранить в БД / уведомить менеджера
    text_to_manager = f"Пользователь:{text} запрашивает расшифровку анализов.\n\n\n#Диалог_с_{update.effective_user.id}"
    await tg_manager_chat_handlers.send_to_chat(update, context, text_to_manager)

    await update.effective_message.reply_text(
        "Отлично. В ближайшее время я с вами свяжусь.\n"
        "Спасибо что доверили нам ваше благополучие!",
        reply_markup=after_form_keyboard()
    )

    context.user_data.clear()
    return ConversationHandler.END

async def cancel_form(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    context.user_data.clear()

    message = update.effective_message
    if message:
        await message.delete()

    await start(update, context)
    return ConversationHandler.END
