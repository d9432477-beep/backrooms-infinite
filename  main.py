
import os
import logging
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
        "Добро пожаловать в бесконечные закулисья!\n\n"
        "Скоро здесь начнётся ваше приключение.\n"
        "Команда /create — создать комнату."
    )

@dp.message(Command("create"))
async def create(message: Message):
    await message.answer(
        "🎮 Система игровых комнат готовится к запуску."
    )

@dp.message()
async def chat(message: Message):
    if not message.text:
        return

    if ai is None:
        await message.answer("ИИ пока не готов.")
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
        await message.answer(
            answer or "ИИ не смог сформировать ответ."
        )

    except Exception:
        logger.exception("AI error")
        await message.answer("⚠️ Ошибка ИИ. Попробуй ещё раз.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    global bot, ai

    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN отсутствует в Environment")

    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY отсутствует в Environment")

    if not WEBHOOK_URL:
        raise RuntimeError("WEBHOOK_URL отсутствует в Environment")

    bot = Bot(token=BOT_TOKEN)
    ai = AsyncGroq(api_key=GROQ_API_KEY)

    try:
        await bot.set_webhook(
            f"{WEBHOOK_URL.rstrip('/')}/webhook"
        )
        logger.info("BACKROOMS INFINITE webhook configured")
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
        raise HTTPException(status_code=503, detail="Bot not ready")

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)

    return {"ok": True}
