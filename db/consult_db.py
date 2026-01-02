import aiosqlite
import datetime
import asyncio
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

db_path='after_tests.db'
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # на уровень выше папки db
CREDS_PATH = os.path.join(BASE_DIR, "docs", "after-tests-db-e0cd34372c4a.json")

async def init_db():
        async with aiosqlite.connect(db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users_dialogs (
                    user_id INTEGER PRIMARY KEY,
                    dialog TEXT NOT NULL
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS users_data (
                    user_id INTEGER PRIMARY KEY,
                    check_date TEXT,
                    inn TEXT,
                    name TEXT
                )
            """)


            await db.execute("""
                        CREATE TABLE IF NOT EXISTS message_links (
                            group_message_id INTEGER PRIMARY KEY,
                            user_id INTEGER NOT NULL
                        )
                    """)


            await db.execute("""
                        CREATE TABLE IF NOT EXISTS user_answer_state (
                            user_id INTEGER PRIMARY KEY,
                            manager_message_id TEXT
                        )
                    """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS dialog_states (
                    user_id INTEGER PRIMARY KEY,
                    dialog_state TEXT NOT NULL
                )
            """)


            await db.execute("""
                CREATE TABLE IF NOT EXISTS api_keys (
                    key TEXT PRIMARY KEY,
                    is_active BOOLEAN DEFAULT 1
                )
            """)

            await db.commit()
        await sync_from_google_sheets()


# ==== Настройки Google API ====
SCOPE = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
SPREADSHEET_NAME = "after_tests_db"  # Имя файла в Google Sheets


# ==== Подключение к Google Sheets ====
def get_sheet():
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_PATH, SCOPE)
    client = gspread.authorize(creds)
    sheet = client.open(SPREADSHEET_NAME)
    return {
        "users_dialogs": sheet.worksheet("users_dialogs"),
        "users_data": sheet.worksheet("users_data"),
        "message_links": sheet.worksheet("message_links"),
        "user_answer_state": sheet.worksheet("user_answer_state"),
        "dialog_states": sheet.worksheet("dialog_states"),
        "api_keys": sheet.worksheet("api_keys")
    }

# ==== Загрузка данных из Google Sheets в SQLite ====
async def sync_from_google_sheets():
    sheets = get_sheet()
    async with aiosqlite.connect(db_path) as db:
        # Очистка таблиц
        await db.execute("DELETE FROM users_dialogs")
        await db.execute("DELETE FROM users_data")

        # users_dialogs
        rows = sheets["users_dialogs"].get_all_values()[1:]
        for r in rows:
            user_id, dialog = r
            await db.execute(
                "INSERT INTO users_dialogs (user_id, dialog) VALUES (?, ?)",
                (int(user_id), dialog)
            )

        # users_data
        rows = sheets["users_data"].get_all_values()[1:]
        for r in rows:
            user_id, check_date, inn, name = r
            await db.execute(
                "INSERT INTO users_data (user_id, check_date, inn, name) VALUES (?, ?, ?, ?)",
                (int(user_id), check_date, inn, name)
            )

        # message_links
        rows = sheets["message_links"].get_all_values()[1:]
        for r in rows:
            group_message_id, user_id = r
            await db.execute(
                "INSERT INTO message_links (group_message_id, user_id) VALUES (?, ?)",
                (int(group_message_id), int(user_id))
            )

        # user_answer_state
        rows = sheets["user_answer_state"].get_all_values()[1:]
        for r in rows:
            user_id, manager_message_id = r
            await db.execute(
                "INSERT INTO user_answer_state (user_id, manager_message_id) VALUES (?, ?)",
                (int(user_id), manager_message_id if manager_message_id else None)
            )

        # dialog_states
        rows = sheets["dialog_states"].get_all_values()[1:]
        for r in rows:
            user_id, dialog_state = r
            await db.execute(
                "INSERT INTO dialog_states (user_id, dialog_state) VALUES (?, ?)",
                (int(user_id), dialog_state)
            )


        # api_keys
        api_keys = sheets["api_keys"].get_all_values()[1:]  # пропустить заголовок
        for row in api_keys:
            key, is_active = row
            await db.execute(
                "INSERT OR IGNORE INTO api_keys (key, is_active) VALUES (?, ?)",
                (key.strip(), is_active.strip() == "TRUE")
            )

        await db.commit()
        print("[✅] Данные из Google Sheets загружены в SQLite")

# ==== Выгрузка данных из SQLite в Google Sheets ====
async def sync_to_google_sheets():
    sheets = get_sheet()
    async with aiosqlite.connect(db_path) as db:

        # users_dialogs
        async with db.execute("SELECT user_id, dialog FROM users_dialogs") as cur:
            rows = await cur.fetchall()
        sheets["users_dialogs"].clear()
        sheets["users_dialogs"].update("A1", [["user_id", "dialog"]] + rows)

        # users_data
        async with db.execute("SELECT user_id, check_date, inn, name FROM users_data") as cur:
            rows = await cur.fetchall()
        sheets["users_data"].clear()
        sheets["users_data"].update("A1", [["user_id", "check_date", "inn", "name"]] + rows)

        # message_links
        async with db.execute("SELECT group_message_id, user_id FROM message_links") as cur:
            rows = await cur.fetchall()
        sheets["message_links"].clear()
        sheets["message_links"].update("A1", [["group_message_id", "user_id"]] + rows)

        # user_answer_state
        async with db.execute("SELECT user_id, manager_message_id FROM user_answer_state") as cur:
            rows = await cur.fetchall()
        sheets["user_answer_state"].clear()
        sheets["user_answer_state"].update("A1", [["user_id", "manager_message_id"]] + rows)

        # dialog_states
        async with db.execute("SELECT user_id, dialog_state FROM dialog_states") as cur:
            rows = await cur.fetchall()
        sheets["dialog_states"].clear()
        sheets["dialog_states"].update("A1", [["user_id", "dialog_state"]] + rows)

        # api_keys
        try:
            async with db.execute("SELECT * FROM api_keys") as cursor:
                keys = await cursor.fetchall()
            header = ["key", "is_active"]
            data = [[row[0], "TRUE" if row[1] else "FALSE"] for row in keys]
            sheet = sheets["api_keys"]
            sheet.clear()
            sheet.update('A1', [header] + data)
            print("[✅] api_keys обновлены")
        except Exception as e:
            print(f"[❌] Ошибка api_keys: {e}")
        print("[✅] Данные из SQLite выгружены в Google Sheets")

# ==== Периодическая синхронизация ====
async def periodic_sync(interval: int = 3600):
    while True:
        await asyncio.sleep(interval)
        try:
            await sync_to_google_sheets()
            print(f"Успешная синхронизация.")
        except Exception as e:
            print(f"Ошибка при синхронизации в Google Sheets: {e}")


#______ #USERS_DATA
async def add_user(
    user_id: int,
    check_date: str = None,
    inn: str = None,
    name: str = None,
):

    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            INSERT OR REPLACE INTO users_data 
            (user_id, check_date, inn, name)
            VALUES (?, ?, ?, ?)
        """, (user_id, check_date, inn, name))
        await db.commit()

async def get_user(user_id: int) -> dict | None:
    async with aiosqlite.connect(db_path) as db:
        cursor = await db.execute(
            "SELECT user_id, check_date, inn, name FROM users_data WHERE user_id = ?",
            (user_id,)
        )
        row = await cursor.fetchone()
        if row:
            return {
                "user_id": row[0],
                "check_date": row[1],
                "inn": row[2],
                "name": row[3],
            }
        return None

async def delete_user(user_id: int):
    async with aiosqlite.connect(db_path) as db:
        await db.execute(
            "DELETE FROM users_data WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()

#______ #API_KEYS
async def get_active_keys() -> list[str]:
    async with aiosqlite.connect(db_path) as db:
        async with db.execute("SELECT key FROM api_keys WHERE is_active=1") as cursor:
            rows = await cursor.fetchall()
            return [row[0] for row in rows]

async def deactivate_key(api_key: str):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("UPDATE api_keys SET is_active = 0 WHERE key=?", (api_key,))
        await db.commit()
    try:
        await sync_to_google_sheets()
    except Exception as e:
        print(f"Не удалось синхронизировать ключи: {e}")

#______ #DIALOG_STATE
async def set_dialog_state(user_id: int, state: str):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            INSERT INTO dialog_states (user_id, dialog_state)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET dialog_state=excluded.dialog_state
        """, (user_id, state))
        await db.commit()

async def get_dialog_state(user_id: int) -> str | None:
    async with aiosqlite.connect(db_path) as db:
        async with db.execute("""
            SELECT dialog_state FROM dialog_states WHERE user_id = ?
        """, (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def delete_dialog_state(user_id: int):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            DELETE FROM dialog_states WHERE user_id = ?
        """, (user_id,))
        await db.commit()

#______
async def save_message_link(group_msg_id: int, user_id: int):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            INSERT OR REPLACE INTO message_links (group_message_id, user_id)
            VALUES (?, ?)
        """, (group_msg_id, user_id))
        await db.commit()

async def get_user_id_by_group_message(group_msg_id: int):
    async with aiosqlite.connect(db_path) as db:
        cursor = await db.execute("SELECT user_id FROM message_links WHERE group_message_id = ?", (group_msg_id,))
        row = await cursor.fetchone()
        return row[0] if row else None


#______ #ANSWER_STATE
async def save_user_answer_state(user_id: int, manager_msg_id: int):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("""
            INSERT OR REPLACE INTO user_answer_state (user_id, manager_message_id)
            VALUES (?, ?)
        """, (user_id, manager_msg_id))
        await db.commit()

async def get_user_answer_state(user_id: int):
    async with aiosqlite.connect(db_path) as db:
        cursor = await db.execute("SELECT manager_message_id FROM user_answer_state WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        return row[0] if row else None

async def delete_user_answer_state(user_id: int):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("DELETE FROM user_answer_state WHERE user_id = ?", (user_id,))
        await db.commit()