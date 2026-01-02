from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from docs import resources
from tg.tg_bot_navigation_main import start
from tg.keyboards import after_form_keyboard, get_manager_keyboard
from tg import tg_manager_chat_handlers
from db import consult_db


async def handle_start_keys(update, context):
    query = update.callback_query
    answer = query.data
    await query.answer()

    # удаляем сообщение с кнопкой
    if query.message:
        await query.message.delete()

    if answer == "staKeys_get_info_by_tests":
        # НИЧЕГО не отправляем здесь
        # этот callback перехватывается ConversationHandler
        return

    elif answer == "staKeys_who_is_tvh":
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=resources.text_about_tvh,
            reply_markup=get_manager_keyboard()
        )

async def handle_back_to_menu(update, context):
    query = update.callback_query
    await query.answer()

    if query.message:
        await query.message.delete()

    await start(update, context)

async def handle_get_manager(update, context):
    query = update.callback_query
    await query.answer()

    if query.message:
        await query.message.delete()

    user_data = await consult_db.get_user(update.effective_user.id)
    text_to_manager = f"{user_data['name']} просит связаться с ним.\n\n\n#Диалог_с_{update.effective_user.id}"
    await tg_manager_chat_handlers.send_to_chat(update, context, text_to_manager)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=(
            "Отлично. В ближайшее время я с вами свяжусь.\n"
            "Пожалуйста, ожидайте."
        ),
        reply_markup=after_form_keyboard()
    )

async def handle_make_message(update, context):
    query = update.callback_query
    await query.answer()

    await consult_db.set_dialog_state(user_id= update.effective_user.id, state= resources.dialog_states_dict["make_message_to_manager"] )

    if query.message:
        await query.message.delete()

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Введите сообщение:"
    )