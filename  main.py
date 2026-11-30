
import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, Update
from groq import AsyncGroq

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ai = AsyncGroq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
Ты — Game Master игры BACKROOMS: INFINITE.

Правила:
1. Игроки самостоятельно управляют своими персонажами.
2. Никогда не описывай действия, мысли и реплики персонажей игроков.
3. Годжо и Сукуна — абсолютные сильнейшие.
4. Ни одно существо не может быть сильнее или равным им.
5. Управляй миром, существами, NPC и событиями.
6. Поддерживай атмосферу Backrooms.
7. Не ограничивай способности игроков.
8. Продолжай историю логично и последовательно.
"""

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👁 BACKROOMS: INFINITE\n\n"
        "Добро пожаловать в бесконечные закулисья.\n\n"
        "Создайте свою игровую комнату командой /create"
    )

@dp.message(Command("create"))
async def create(message: Message):
    await message.answer(
        "🎮 Создание комнаты\n"
        "Система мультиплеера скоро будет подключена."
    )

@dp.message()
async def chat(message: Message):
    if not message.text:
        return

    try:
        response = await ai.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message.text}
            ],
            temperature=0.8,
            max_tokens=1000
        )

        answer = response.choices[0].message.content
        await message.answer(answer or "ИИ не смог сформировать ответ.")

    except Exception:
        logger.exception("AI error")
        await message.answer("⚠️ Ошибка ИИ. Попробуй ещё раз.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot.set_webhook(f"{WEBHOOK_URL}/webhook")
    logger.info("BACKROOMS INFINITE webhook configured")
    yield
    await bot.delete_webhook()
    await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def home():
    return {"status": "BACKROOMS INFINITE online"}

@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"ok": True}
