import aiosqlite
import os
from app.config import settings


async def get_db() -> aiosqlite.Connection:
    os.makedirs(os.path.dirname(settings.database_path), exist_ok=True)
    db = await aiosqlite.connect(settings.database_path)
    db.row_factory = aiosqlite.Row
    return db


async def init_db() -> None:
    db = await get_db()
    async with db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                chat_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                subscribed INTEGER DEFAULT 1,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                event_type TEXT NOT NULL,
                message TEXT NOT NULL,
                sent_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (chat_id) REFERENCES users(chat_id)
            )
        """)
        await db.commit()


async def add_user(chat_id: int, username: str | None, first_name: str | None) -> None:
    db = await get_db()
    async with db:
        await db.execute(
            "INSERT OR IGNORE INTO users (chat_id, username, first_name) VALUES (?, ?, ?)",
            (chat_id, username, first_name),
        )
        await db.commit()


async def remove_user(chat_id: int) -> None:
    db = await get_db()
    async with db:
        await db.execute(
            "UPDATE users SET subscribed = 0 WHERE chat_id = ?", (chat_id,)
        )
        await db.commit()


async def get_subscribed_users() -> list[int]:
    db = await get_db()
    async with db:
        cursor = await db.execute(
            "SELECT chat_id FROM users WHERE subscribed = 1"
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows]


async def get_stats() -> dict:
    db = await get_db()
    async with db:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        total_users = (await cursor.fetchone())[0]
        cursor = await db.execute("SELECT COUNT(*) FROM users WHERE subscribed = 1")
        subscribed_users = (await cursor.fetchone())[0]
        cursor = await db.execute("SELECT COUNT(*) FROM notifications")
        total_notifications = (await cursor.fetchone())[0]
        return {
            "total_users": total_users,
            "subscribed_users": subscribed_users,
            "total_notifications": total_notifications,
        }


async def log_notification(chat_id: int, event_type: str, message: str) -> None:
    db = await get_db()
    async with db:
        await db.execute(
            "INSERT INTO notifications (chat_id, event_type, message) VALUES (?, ?, ?)",
            (chat_id, event_type, message),
        )
        await db.commit()
