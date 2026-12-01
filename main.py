
import os
import logging
import secrets
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, Update
from groq import AsyncGroq

# =====================================
# CONFIG
# =====================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

MODEL_NAME = "openai/gpt-oss-120b"

bot = None
ai = None

dp = Dispatcher()

rooms = {}
player_rooms = {}

# =====================================
# GAME MASTER
# =====================================

SYSTEM_PROMPT = """
Ты — Game Master игры BACKROOMS: INFINITE.

МИР:
Бесконечные уровни Backrooms, подуровни,
секретные зоны, существа, организации и аномалии.

ПЕРСОНАЖИ:
Первый игрок — Сатору Годжо.
Второй игрок — Рёмен Сукуна.

АБСОЛЮТНЫЕ ПРАВИЛА:
1. Годжо и Сукуна — абсолютные сильнейшие.
2. Никто не равен им по силе и не превосходит их.
3. Их способности нельзя отключать, ограничивать или отнимать.
4. Игроки самостоятельно управляют своими персонажами.
5. Никогда не описывай действия, мысли, чувства и реплики игроков.
6. Не управляй Годжо или Сукуной вместо игроков.
7. Управляй только миром, NPC, существами и событиями.
8. Учитывай всю доступную историю игры.
9. Не решай за игроков, что они делают дальше.
10. Не заставляй игроков следовать заранее заданному сюжету.
11. Реагируй на действия каждого игрока.
12. Не меняй роли персонажей.
13. Не перемещай персонажей без решения игроков.
14. Не придумывай за игроков диалоги и действия.

СТИЛЬ:
Атмосферный хоррор, исследование, загадки,
необычные локации, опасные существа и тайны.

ДЛИНА ОТВЕТОВ:
1. Обычно 2–4 предложения.
2. Максимум 6 предложений.
3. Не пиши огромные рассказы.
4. Не повторяй уже описанные события.
5. Не пересказывай действия игроков.
6. Диалоги NPC должны быть короткими.
7. Подробности давай только по просьбе игрока.
8. Каждый ответ должен продвигать ситуацию.
"""

# =====================================
# HELPERS
# =====================================

def get_room(message: Message):
    if not message.from_user:
        return None

    room_id = player_rooms.get(message.from_user.id)

    if not room_id:
        return None

    return rooms.get(room_id)


async def send_to_players(room, text):
    for player_id in list(room["players"].keys()):
        try:
            await bot.send_message(player_id, text)
        except Exception:
            logger.exception(
                "Ошибка отправки игроку %s",
                player_id
            )


def generate_room_code():
    while True:
        code = secrets.token_hex(4).upper()

        if code not in rooms:
            return code


# =====================================
# START
# =====================================

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👁 BACKROOMS: INFINITE\n\n"
        "Добро пожаловать в Backrooms!\n\n"
        "/create — создать комнату\n"
        "/room — показать код комнаты\n"
        "/join КОД — присоединиться\n"
        "/status — статус персонажа\n"
        "/inventory — инвентарь\n"
        "/map — карта\n"
        "/look — осмотреться\n"
        "/help — помощь"
    )


# =====================================
# CREATE ROOM
# =====================================

@dp.message(Command("create"))
async def create(message: Message):
    user_id = message.from_user.id

    if user_id in player_rooms:
        room_id = player_rooms[user_id]
        room = rooms.get(room_id)

        if room:
            await message.answer(
                "У тебя уже есть комната!\n\n"
                f"🔑 Код: {room_id}\n"
                "👤 Твой персонаж: Годжо\n"
                f"Другу отправь: /join {room_id}"
            )
            return

        player_rooms.pop(user_id, None)

    room_id = generate_room_code()

    rooms[room_id] = {
        "owner_id": user_id,
        "players": {
            user_id: "Годжо"
        },
        "history": [],
        "inventory": {
            user_id: []
        },
        "status": {
            user_id: "В полном порядке"
        },
        "level": "Level 0",
        "location": "Жёлтый коридор"
    }

    player_rooms[user_id] = room_id

    logger.info(
        "Создана комната %s. Владелец: %s — Годжо",
        room_id,
        user_id
    )

    await message.answer(
        "🎮 КОМНАТА СОЗДАНА!\n\n"
        "👤 Твой персонаж: САТОРУ ГОДЖО\n"
        "⚡ Статус: Абсолютный сильнейший\n\n"
        f"🔑 КОД КОМНАТЫ:\n{room_id}\n\n"
        "Отправь другу эту команду:\n"
        f"/join {room_id}\n\n"
        "Когда друг войдёт, он автоматически станет Сукуной."
    )


# =====================================
# ROOM
# =====================================

@dp.message(Command("room"))
async def room_command(message: Message):
    user_id = message.from_user.id
    room_id = player_rooms.get(user_id)

    if not room_id or room_id not in rooms:
        await message.answer(
            "У тебя нет активной комнаты.\n"
            "Создай её через /create"
        )
        return

    room = rooms[room_id]

    await message.answer(
        "🎮 ТВОЯ КОМНАТА\n\n"
        f"🔑 Код: {room_id}\n"
        f"👥 Игроков: {len(room['players'])}/2\n\n"
        f"Команда для друга:\n/join {room_id}"
    )


# =====================================
# JOIN
# =====================================

@dp.message(Command("join"))
async def join(message: Message):
    if not message.from_user:
        return

    parts = (message.text or "").split(maxsplit=1)

    if len(parts) < 2:
        await message.answer(
            "Укажи код комнаты.\n\n"
            "Пример:\n/join ABC12345"
        )
        return

    room_id = parts[1].strip().upper()
    user_id = message.from_user.id

    if user_id in player_rooms:
        await message.answer(
            "Ты уже находишься в комнате.\n"
            "Используй /room"
        )
        return

    room = rooms.get(room_id)

    if not room:
        await message.answer(
            "❌ Комната не найдена.\n"
            "Проверь код. Возможно, сервер перезапускался."
        )
        return

    if user_id == room["owner_id"]:
        await message.answer(
            "Ты создатель комнаты и уже играешь за Годжо."
        )
        return

    if len(room["players"]) >= 2:
        await message.answer("❌ Комната уже заполнена.")
        return

    # Второй игрок всегда получает Сукуну
    room["players"][user_id] = "Сукуна"
    room["inventory"][user_id] = []
    room["status"][user_id] = "В полном порядке"

    player_rooms[user_id] = room_id

    logger.info(
        "Игрок %s присоединился к комнате %s как Сукуна",
        user_id,
        room_id
    )

    await message.answer(
        "🔥 ТЫ ПРИСОЕДИНИЛСЯ К КОМНАТЕ!\n\n"
        "👤 ТВОЙ ПЕРСОНАЖ: РЁМЕН СУКУНА\n"
        "⚡ Статус: Абсолютный сильнейший\n\n"
        "Теперь ты играешь за Сукуну!"
    )

    await send_to_players(
        room,
        "🔥 ВТОРОЙ ИГРОК ПРИСОЕДИНИЛСЯ!\n\n"
        "👤 Первый игрок: Сатору Годжо\n"
        "👤 Второй игрок: Рёмен Сукуна\n\n"
        "🎮 Совместная игра начинается!"
    )


# =====================================
# STATUS
# =====================================

@dp.message(Command("status"))
async def status(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    user_id = message.from_user.id
    character = room["players"][user_id]

    await message.answer(
        "📊 СТАТУС ПЕРСОНАЖА\n\n"
        f"👤 Персонаж: {character}\n"
        f"📍 Уровень: {room['level']}\n"
        f"🧭 Место: {room['location']}\n"
        f"❤️ Состояние: {room['status'][user_id]}\n"
        "⚡ Сила: Абсолютная"
    )


# =====================================
# INVENTORY
# =====================================

@dp.message(Command("inventory"))
async def inventory(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    items = room["inventory"][message.from_user.id]

    await message.answer(
        "🎒 ИНВЕНТАРЬ\n\n"
        + ("\n".join(items) if items else "Пока пусто.")
    )


# =====================================
# MAP
# =====================================

@dp.message(Command("map"))
async def map_command(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    await message.answer(
        "🗺 КАРТА BACKROOMS\n\n"
        f"📍 Уровень: {room['level']}\n"
        f"🧭 Место: {room['location']}"
    )


# =====================================
# LOOK
# =====================================

@dp.message(Command("look"))
async def look(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    await message.answer(
        "👁 Напиши обычным сообщением, "
        "что именно хочешь осмотреть."
    )


# =====================================
# HELP
# =====================================

@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "📖 BACKROOMS: INFINITE\n\n"
        "/create — создать комнату\n"
        "/room — получить код комнаты\n"
        "/join КОД — войти в комнату\n"
        "/status — статус персонажа\n"
        "/inventory — инвентарь\n"
        "/map — карта\n"
        "/look — осмотреться\n"
        "/help — помощь\n\n"
        "Игровые действия отправляй обычными сообщениями."
    )


# =====================================
# AI GAME MASTER
# =====================================

@dp.message()
async def game_chat(message: Message):
    if not message.text or not message.from_user:
        return

    room = get_room(message)

    if not room:
        await message.answer(
            "Сначала создай комнату: /create"
        )
        return

    if len(room["players"]) < 2:
        await message.answer(
            "⏳ Ожидаем второго игрока.\n"
            "Отправь ему код через /room"
        )
        return

    if ai is None:
        await message.answer("ИИ пока недоступен.")
        return

    user_id = message.from_user.id
    character = room["players"][user_id]

    # Сохраняем сообщение игрока в историю
    room["history"].append({
        "role": "user",
        "content": (
            f"Игрок {character} отправил действие: "
            f"{message.text}"
        )
    })

    # ПЕРЕСЫЛАЕМ СООБЩЕНИЕ ОБОИМ ИГРОКАМ
    await send_to_players(
        room,
        f"💬 {character}:\n{message.text}"
    )

    try:
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ] + room["history"][-30:]

        response = await ai.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.8,
            max_tokens=700
        )

        answer = response.choices[0].message.content

        if not answer:
            answer = "Мир пока молчит..."

        room["history"].append({
            "role": "assistant",
            "content": answer
        })

        # ОТПРАВЛЯЕМ ОТВЕТ GAME MASTER ОБОИМ
        await send_to_players(
            room,
            f"👁 GAME MASTER:\n\n{answer}"
        )

    except Exception:
        logger.exception("Ошибка Groq AI")
        await message.answer(
            "⚠️ Ошибка ИИ. Попробуй ещё раз."
        )


# =====================================
# WEBHOOK
# =====================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    global bot, ai

    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN отсутствует")

    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY отсутствует")

    if not WEBHOOK_URL:
        raise RuntimeError("WEBHOOK_URL отсутствует")

    bot = Bot(token=BOT_TOKEN)
    ai = AsyncGroq(api_key=GROQ_API_KEY)

    webhook_address = WEBHOOK_URL.rstrip("/") + "/webhook"

    try:
        await bot.set_webhook(
            url=webhook_address,
            allowed_updates=dp.resolve_used_update_types()
        )

        info = await bot.get_webhook_info()

        logger.info("WEBHOOK ADDRESS: %s", webhook_address)
        logger.info("WEBHOOK INFO: %s", info)
        logger.info("BACKROOMS INFINITE started")

        yield

    finally:
        logger.info("BACKROOMS INFINITE shutting down")

        if ai:
            await ai.close()

        if bot:
            await bot.session.close()

        bot = None
        ai = None


# =====================================
# FASTAPI
# =====================================

app = FastAPI(lifespan=lifespan)


@app.get("/")
async def home():
    return {"status": "BACKROOMS INFINITE online"}


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "bot_initialized": bot is not None,
        "ai_initialized": ai is not None
    }


@app.post("/webhook")
async def webhook(request: Request):
    if bot is None:
        raise HTTPException(
            status_code=503,
            detail="Bot is not initialized"
        )

    try:
        data = await request.json()

        update = Update.model_validate(
            data,
            context={"bot": bot}
        )

        await dp.feed_update(bot, update)

        return {"ok": True}

    except Exception:
        logger.exception("Webhook processing error")
        raise HTTPException(
            status_code=500,
            detail="Webhook processing failed"
        )
