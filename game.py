
import random
import string
import aiosqlite

from database import DB_PATH


def generate_room_code():
    return "".join(
        random.choices(
            string.ascii_uppercase + string.digits,
            k=6
        )
    )


async def create_room(user_id, username):
    async with aiosqlite.connect(DB_PATH) as db:

        for _ in range(10):
            code = generate_room_code()

            try:
                await db.execute(
                    """
                    INSERT INTO rooms (code, owner_id)
                    VALUES (?, ?)
                    """,
                    (code, user_id)
                )

                await db.execute(
                    """
                    INSERT INTO players
                    (room_code, user_id, username)
                    VALUES (?, ?, ?)
                    """,
                    (code, user_id, username)
                )

                await db.commit()
                return code

            except aiosqlite.IntegrityError:
                await db.rollback()

        return None


async def join_room(code, user_id, username):
    code = code.upper().strip()

    async with aiosqlite.connect(DB_PATH) as db:

        cursor = await db.execute(
            "SELECT code FROM rooms WHERE code = ?",
            (code,)
        )

        room = await cursor.fetchone()

        if not room:
            return False, "Комната не найдена."

        cursor = await db.execute(
            """
            SELECT user_id FROM players
            WHERE room_code = ? AND user_id = ?
            """,
            (code, user_id)
        )

        existing = await cursor.fetchone()

        if existing:
            return True, "Ты уже находишься в комнате."

        cursor = await db.execute(
            """
            SELECT COUNT(*) FROM players
            WHERE room_code = ?
            """,
            (code,)
        )

        count = (await cursor.fetchone())[0]

        if count >= 2:
            return False, "Комната уже заполнена."

        await db.execute(
            """
            INSERT INTO players
            (room_code, user_id, username)
            VALUES (?, ?, ?)
            """,
            (code, user_id, username)
        )

        await db.commit()

        return True, "Ты присоединился к комнате!"


async def get_room_players(code):
    async with aiosqlite.connect(DB_PATH) as db:

        cursor = await db.execute(
            """
            SELECT user_id, username, character
            FROM players
            WHERE room_code = ?
            """,
            (code,)
        )

        return await cursor.fetchall()


async def set_character(code, user_id, character):
    allowed = ["Gojo", "Sukuna"]

    if character not in allowed:
        return False

    async with aiosqlite.connect(DB_PATH) as db:

        cursor = await db.execute(
            """
            SELECT 1 FROM players
            WHERE room_code = ? AND user_id = ?
            """,
            (code, user_id)
        )

        if not await cursor.fetchone():
            return False

        await db.execute(
            """
            UPDATE players
            SET character = ?
            WHERE room_code = ? AND user_id = ?
            """,
            (character, code, user_id)
        )

        await db.commit()

        return True


async def get_player_room(user_id):
    async with aiosqlite.connect(DB_PATH) as db:

        cursor = await db.execute(
            """
            SELECT room_code
            FROM players
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,)
        )

        result = await cursor.fetchone()

        return result[0] if result else None
