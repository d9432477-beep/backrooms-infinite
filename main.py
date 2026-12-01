
import os
import logging
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, Update
from groq import AsyncGroq

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

bot = None
ai = None
dp = Dispatcher()

# Временное хранилище игровых комнат
rooms = {}
player_rooms = {}

SYSTEM_PROMPT = """
Ты — Game Master игры BACKROOMS: INFINITE.

МИР:
Бесконечные уровни Backrooms, секретные зоны,
подуровни, существа, организации и аномалии.

ИГРОКИ:
Сатору Годжо и Рёмен Сукуна.

СТРОГИЕ ПРАВИЛА:
1. Игроки полностью управляют своими персонажами.
2. Никогда не описывай действия, мысли и реплики игроков.
3. Годжо и Сукуна — абсолютные сильнейшие.
4. Никто не может быть равным или сильнее их.
5. Не отключай и не ограничивай их способности.
6. Управляй только миром, NPC, существами и событиями.
7. Учитывай предыдущие события разговора.
8. Не решай за игроков, что они делают дальше.
9. Оставляй возможность свободного выбора.
"""

def get_room(message):
    room_id = player_rooms.get(message.from_user.id)
    if not room_id:
        return None
    return rooms.get(room_id)

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👁 BACKROOMS: INFINITE\n\n"
        "Добро пожаловать в бесконечные закулисья!\n\n"
        "/create — создать комнату\n"
        "/join — присоединиться к комнате\n"
        "/help — список команд"
    )

@dp.message(Command("create"))
async def create(message: Message):
    user_id = message.from_user.id

    if user_id in player_rooms:
        await message.answer("Ты уже находишься в комнате.")
        return

    room_id = str(message.chat.id) + "_" + str(user_id)

    rooms[room_id] = {
        "players": {user_id: "Годжо"},
        "history": [],
        "inventory": {
            user_id: []
        },
        "level": "Level 0",
        "location": "Жёлтый коридор",
        "status": {
            user_id: "В полном порядке"
        }
    }

    player_rooms[user_id] = room_id

    await message.answer(
        "🎮 Комната создана!\n\n"
        f"Код комнаты: `{room_id}`\n"
        "Твой персонаж: Сатору Годжо\n\n"
        "Отправь другу код и попроси его написать:\n"
        "/join КОД"
    )

@dp.message(Command("join"))
async def join(message: Message):
    parts = message.text.split(maxsplit=1)

    if len(parts) < 2:
        await message.answer("Использование: /join КОД")
        return

    room_id = parts[1].strip()
    user_id = message.from_user.id

    if room_id not in rooms:
        await message.answer("Комната не найдена.")
        return

    room = rooms[room_id]

    if user_id in player_rooms:
        await message.answer("Ты уже находишься в комнате.")
        return

    if len(room["players"]) >= 2:
        await message.answer("Комната уже заполнена.")
        return

    room["players"][user_id] = "Сукуна"
    room["inventory"][user_id] = []
    room["status"][user_id] = "В полном порядке"

    player_rooms[user_id] = room_id

    await message.answer(
        "🔥 Ты присоединился к комнате!\n"
        "Твой персонаж: Рёмен Сукуна."
    )

    for player_id in room["players"]:
        if player_id != user_id:
            try:
                await bot.send_message(
                    player_id,
                    "🔥 Сукуна присоединился! "
                    "Теперь вы можете играть вместе."
                )
            except Exception:
                logger.exception("Не удалось уведомить игрока")

@dp.message(Command("status"))
async def status(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    user_id = message.from_user.id
    character = room["players"][user_id]

    await message.answer(
        f"👤 Персонаж: {character}\n"
        f"📍 Уровень: {room['level']}\n"
        f"🧭 Место: {room['location']}\n"
        f"❤️ Состояние: {room['status'][user_id]}\n"
        "⚡ Сила: Абсолютная"
    )

@dp.message(Command("inventory"))
async def inventory(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    items = room["inventory"][message.from_user.id]

    await message.answer(
        "🎒 Твой инвентарь:\n\n" +
        ("\n".join(items) if items else "Пока пусто.")
    )

@dp.message(Command("map"))
async def map_command(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    await message.answer(
        "🗺 КАРТА BACKROOMS\n\n"
        f"Текущий уровень: {room['level']}\n"
        f"Местоположение: {room['location']}\n\n"
        "Исследованные уровни будут добавляться сюда."
    )

@dp.message(Command("look"))
async def look(message: Message):
    room = get_room(message)

    if not room:
        await message.answer("Сначала создай комнату: /create")
        return

    await message.answer(
        "👁 Осматривай окружение:\n"
        "Напиши, что именно хочешь изучить."
    )

@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "📖 BACKROOMS: INFINITE\n\n"
        "/create — создать комнату\n"
        "/join КОД — войти в комнату\n"
        "/status — состояние персонажа\n"
        "/inventory — инвентарь\n"
        "/map — карта\n"
        "/look — осмотреться\n"
        "/help — помощь\n\n"
        "Все игровые действия описывай обычными сообщениями."
    )

@dp.message()
async def game_chat(message: Message):
    global ai

    if not message.text:
        return

    room = get_room(message)

    if not room:
        await message.answer(
            "Сначала создай игровую комнату: /create"
        )
        return

    if len(room["players"]) < 2:
        await message.answer(
            "Ожидаем второго игрока. "
            "Пусть он присоединится через /join."
        )
        return

    if ai is None:
        await message.answer("ИИ пока недоступен.")
        return

    user_id = message.from_user.id
    character = room["players"][user_id]

    room["history"].append({
        "role": "user",
        "content": f"Игрок {character}: {message.text}"
    })

    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ] + room["history"][-30:]

        response = await ai.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.8,
            max_tokens=1200
        )

        answer = response.choices[0].message.content

        if not answer:
            answer = "Мир пока молчит..."

        room["history"].append({
            "role": "assistant",
            "content": answer
        })

        # Отправляем ответ обоим игрокам
        for player_id in room["players"]:
            await bot.send_message(player_id, answer)

    except Exception:
        logger.exception("Groq error")
        await message.answer("⚠️ Ошибка ИИ. Попробуй ещё раз.")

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

    try:
        await bot.set_webhook(
            WEBHOOK_URL.rstrip("/") + "/webhook"
        )
        logger.info("BACKROOMS INFINITE started")
        yield
    finally:
        await bot.delete_webhook()
        await bot.session.close()
        await ai.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def home():
    return {"status": "BACKROOMS INFINITE online"}

@app.post("/webhook")
async def webhook(request: Request):
    if bot is None:
        raise HTTPException(status_code=503)

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)

    return {"ok": True}
