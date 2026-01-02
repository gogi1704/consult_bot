from dotenv import load_dotenv
import os
from tg.tg_bot_navigation_main import *
from ai.open_ai_main import get_gpt_answer
import nest_asyncio
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from telegram import BotCommand, BotCommandScopeDefault
from db import consult_db
from db.consult_db import periodic_sync
from tg.tg_handlers_error import error_handler
from tg.tg_handle_keyboards import handle_start_keys, handle_back_to_menu, handle_get_manager, handle_make_message
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    filters,
)
from tg.tg_handlers_anketa import *
from tg.tg_manager_chat_handlers import handle_manager_reply, handle_reply_button_pressed

load_dotenv()
TOKEN = os.environ.get("TG_TOKEN")

# async def consent_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
#     query = update.callback_query
#     user_data = await dialogs_db.get_user(user_id=update.effective_user.id)
#     await query.answer()
#     try:
#         await context.bot.delete_message(
#             chat_id=query.message.chat.id,
#             message_id=query.message.message_id
#         )
#     except Exception as e:
#         print("Ошибка при удалении сообщения:", e)
#
#     if query.data == "consent_yes":
#         await dialogs_db.set_dialog_state(update.effective_user.id, resources.dialog_states_dict["get_number"])
#
#         await dialogs_db.add_user(user_id=update.effective_user.id,
#                                   name=user_data['name'],
#                                   is_medosomotr=user_data['is_medosomotr'],
#                                   phone= user_data["phone"],
#                                   register_date=user_data['register_date'],
#                                   from_manager = "from_manager",
#                                   privacy_policy_date = datetime.datetime.now(datetime.UTC),
#                                   )
#         # Записать в диалог
#         await dialogs_db.append_answer(telegram_id=update.effective_user.id,text=f"Менеджер сказал: {resources.get_number_text}")
#         # Отправить новое сообщение в чат с выбором пользователя
#         await context.bot.send_message(chat_id=update.effective_user.id, text= resources.privacy_policy_true)
#
#         await context.bot.send_message(chat_id=update.effective_user.id,text=resources.get_number_text)
#
#     elif query.data == "consent_no":
#         await dialogs_db.set_dialog_state(update.effective_user.id, resources.dialog_states_dict["new_state"])
#         await dialogs_db.add_user(user_id=update.effective_user.id,
#                                   name=user_data['name'],
#                                   is_medosomotr=user_data['is_medosomotr'],
#                                   phone= user_data["phone"],
#                                   register_date=user_data['register_date'],
#                                   from_manager = "from_manager",
#                                   privacy_policy_date = datetime.datetime.now(datetime.UTC),
#                                   )
#
#         await context.bot.send_message(chat_id=update.effective_user.id,text=resources.privacy_policy_false)
#
#         await context.bot.send_message(chat_id=update.effective_user.id, text="Спасибо за ответы. До встречи на медосмотре!")

form_handler = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(
            start_form_callback,
            pattern="^staKeys_get_info_by_tests$"
        )
    ],
    states={
        DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, process_date)],
        INN: [MessageHandler(filters.TEXT & ~filters.COMMAND, process_inn)],
        FIO: [MessageHandler(filters.TEXT & ~filters.COMMAND, process_fio)],
    },
    fallbacks=[
        CallbackQueryHandler(cancel_form, pattern="^form_cancel$")
    ],
    allow_reentry=True,
)

async def main():
    await consult_db.init_db()
    asyncio.create_task(periodic_sync())

    application = Application.builder().token(TOKEN).concurrent_updates(True).build()
    # await get_gpt_answer("test", "test", context= application)

    print('Бот запущен...')
    await application.bot.set_my_commands([
        BotCommand("start", "Старт")
        # BotCommand("clear_and_restart", "Очистить и перезапустить бот")
    ], scope=BotCommandScopeDefault())

    application.add_error_handler(error_handler)
    application.add_handler(CommandHandler('start', start))
    application.add_handler(form_handler)

    # application.add_handler(CommandHandler('update_db', update_db))
    # application.add_handler(CommandHandler("clear_and_restart", clear_all))
    # application.add_handler(CommandHandler("stop_privacy", stop_privacy))
    # application.add_handler(CallbackQueryHandler(consent_button_handler, pattern="^consent_"))
    # application.add_handler(CallbackQueryHandler(handle_toggle, pattern="^(toggle:|done)"))
    # application.add_handler(CallbackQueryHandler(handle_dop_analizy, pattern="^dop_"))
    # application.add_handler(CallbackQueryHandler(handle_dopDop_analizy, pattern="^dopDop_"))

    application.add_handler(CallbackQueryHandler(handle_start_keys, pattern="^staKeys_"))
    application.add_handler(CallbackQueryHandler(handle_back_to_menu, pattern="^back_to_menu"))
    application.add_handler(CallbackQueryHandler(handle_get_manager, pattern="^get_manager"))
    application.add_handler(CallbackQueryHandler(handle_make_message, pattern="^make_message"))


    # application.add_handler(CallbackQueryHandler(handle_remind, pattern="^remind:"))
    # application.add_handler(MessageHandler(filters.ChatType.CHANNEL, handle_channel_post))
    application.add_handler(CallbackQueryHandler(handle_reply_button_pressed, pattern=r"^reply_to_manager\|"))
    application.add_handler(MessageHandler(filters.ChatType.GROUPS & filters.TEXT, handle_manager_reply))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))


    await application.run_polling()
    print('Бот остановлен')

if __name__ == "__main__":
    import asyncio


    nest_asyncio.apply()
    asyncio.run(main())

