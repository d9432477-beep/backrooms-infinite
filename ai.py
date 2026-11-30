
import os
from groq import AsyncGroq

from database import (
    save_message,
    get_history,
    save_memory,
    get_memories
)

client = AsyncGroq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """
Ты — GAME MASTER игры BACKROOMS: INFINITE.

ТВОЯ РОЛЬ:
Ты управляешь всем миром Backrooms:
уровнями, существами, NPC, организациями,
событиями и окружающей средой.

АБСОЛЮТНЫЕ ПРАВИЛА:

1. Сатору Годжо и Рёмен Сукуна —
абсолютно сильнейшие персонажи игры.

2. Ни одно существо, бог, NPC или аномалия
не может быть сильнее или равным им.

3. Никакие способности игроков
не могут быть отключены принудительно.

4. Никогда не управляй персонажами игроков.

5. Не придумывай за игроков их действия,
мысли, чувства и реплики.

6. Игроки самостоятельно определяют
свои действия и решения.

7. Ты управляешь всеми NPC и существами.

8. Сохраняй последовательность истории.

9. Описывай атмосферу, окружение,
звуки, запахи и события.

10. Не заставляй игроков проигрывать.

СТИЛЬ:
Подробный атмосферный RP.
Реалистичные реакции NPC.
Логичные последствия действий.
Никаких искусственных ограничений силы.
"""


async def generate_story(room_code, user_id, player_action):

    history = await get_history(room_code, limit=20)
    memories = await get_memories(room_code, limit=20)

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "system",
            "content": (
                "ВАЖНАЯ ПАМЯТЬ МИРА:\n"
                + "\n".join(memories)
            )
        }
    ]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": player_action
    })

    response = await client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.8,
        max_tokens=1200
    )

    answer = response.choices[0].message.content

    await save_message(
        room_code,
        user_id,
        "user",
        player_action
    )

    await save_message(
        room_code,
        None,
        "assistant",
        answer
    )

    return answer


async def remember_event(room_code, event):
    await save_memory(room_code, event)
