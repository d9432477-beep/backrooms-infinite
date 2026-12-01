
import aiosqlite
import json
import os

DB_PATH = os.getenv("DB_PATH", "backrooms.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                room_id TEXT PRIMARY KEY,
                level TEXT DEFAULT 'Level 0',
                location TEXT DEFAULT 'Жёлтый коридор',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                room_id TEXT,
                character TEXT,
                status TEXT DEFAULT 'В полном порядке',
                inventory TEXT DEFAULT '[]',
                FOREIGN KEY(room_id) REFERENCES rooms(room_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS game_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id TEXT,
                role TEXT,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(room_id) REFERENCES rooms(room_id)
            )
        """)

        await db.commit()


async def create_room(room_id, user_id, character="Годжо"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO rooms (room_id) VALUES (?)",
            (room_id,)
        )

        await db.execute(
            """INSERT INTO players
            (user_id, room_id, character)
            VALUES (?, ?, ?)""",
            (user_id, room_id, character)
        )

        await db.commit()


async def get_room(room_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute(
            "SELECT * FROM rooms WHERE room_id = ?",
            (room_id,)
        )

        row = await cursor.fetchone()
        return dict(row) if row else None


async def add_player(user_id, room_id, character="Сукуна"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO players
            (user_id, room_id, character)
            VALUES (?, ?, ?)""",
            (user_id, room_id, character)
        )

        await db.commit()


async def get_player(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute(
            "SELECT * FROM players WHERE user_id = ?",
            (user_id,)
        )

        row = await cursor.fetchone()
        if not row:
            return None

        player = dict(row)
        player["inventory"] = json.loads(player["inventory"])
        return player


async def update_status(user_id, status):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE players SET status = ? WHERE user_id = ?",
            (status, user_id)
        )
        await db.commit()


async def add_item(user_id, item):
    player = await get_player(user_id)

    if not player:
        return

    inventory = player["inventory"]
    inventory.append(item)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE players SET inventory = ? WHERE user_id = ?",
            (json.dumps(inventory, ensure_ascii=False), user_id)
        )
        await db.commit()


async def save_history(room_id, role, content):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO game_history
            (room_id, role, content)
            VALUES (?, ?, ?)""",
            (room_id, role, content)
        )
        await db.commit()


async def get_history(room_id, limit=30):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        cursor = await db.execute(
            """SELECT role, content FROM game_history
            WHERE room_id = ?
            ORDER BY id DESC LIMIT ?""",
            (room_id, limit)
        )

        rows = await cursor.fetchall()
        return [dict(row) for row in reversed(rows)]


async def update_location(room_id, level, location):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """UPDATE rooms
            SET level = ?, location = ?
            WHERE room_id = ?""",
            (level, location, room_id)
        )
        await db.commit()
