from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def start_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Запросить расшифровку анализов", callback_data="staKeys_get_info_by_tests")],
        [InlineKeyboardButton("Кто такая Татьяна Витальевна", callback_data="staKeys_who_is_tvh")],
        [InlineKeyboardButton("Написать менеджеру", callback_data="make_message")]
    ])

def back_keyboard():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Выйти из анкеты", callback_data="form_cancel")]]
    )

def after_form_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "Вернуться в главное меню",
                callback_data="back_to_menu"
            )
        ],
        [
            InlineKeyboardButton(
                "Кто такая ТВХ",
                callback_data="staKeys_who_is_tvh"
            )
        ]
    ])

def get_manager_keyboard():
    return InlineKeyboardMarkup([
            [InlineKeyboardButton("Вернуться в главное меню", callback_data="back_to_menu")],
            [InlineKeyboardButton("Связаться с ТВХ", callback_data="get_manager")]
        ])