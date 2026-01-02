from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ChatAction
from docs import resources
from tg.keyboards import start_keyboard
from db import consult_db
from tg import tg_manager_chat_handlers




async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    user = await consult_db.get_user(user_id)
    print(user)
    if user is None:
        await consult_db.add_user(user_id=user_id, check_date= None)

    await context.bot.send_message(
        chat_id=chat_id,
        text= resources.text_start,
        reply_markup= start_keyboard()
    )

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    state = await consult_db.get_dialog_state(update.effective_user.id)
    user_data = await consult_db.get_user(update.effective_user.id)
    manager_msg_id = await consult_db.get_user_answer_state(update.effective_user.id)
    if manager_msg_id is not None:
        # Получили ответ → очищаем состояние
        await consult_db.delete_user_answer_state(update.effective_user.id)

        # Отправляем сообщение в группу
        await tg_manager_chat_handlers.send_to_chat(
            update, context,
            message_text=f"📨 Пользователь ответил:\n\n{update.message.text}\n\n\n#Диалог_с_{update.effective_user.id}"
        )

        await update.message.reply_text("✅ Ваш ответ отправлен менеджеру.")
        return

    if state == resources.dialog_states_dict["make_message_to_manager"]:
        await consult_db.delete_dialog_state(update.effective_user.id)
        text_to_manager = f"Пользователь {user_data['name']}, пишет:\n{text}.\n\n\n#Диалог_с_{update.effective_user.id}"
        await tg_manager_chat_handlers.send_to_chat(update, context, text_to_manager)

    else:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Чтобы написать менеджеру, необходимо нажать соответствующую кнопку, а уже после вводить сообщение."
        )
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
        await start(update, context)



