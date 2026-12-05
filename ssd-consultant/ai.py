import asyncio
from pathlib import Path

from openai import OpenAI

from config import OPENAI_API_KEY, OPENAI_MODEL, PROMPT_FILE

BASE_DIR = Path(__file__).resolve().parent
PROMPT_PATH = BASE_DIR / PROMPT_FILE

if not OPENAI_API_KEY:
    raise RuntimeError("Не задан OPENAI_API_KEY в файле .env")

if not PROMPT_PATH.is_file():
    raise FileNotFoundError(f"Файл инструкции не найден: {PROMPT_PATH}")

client = OpenAI(api_key=OPENAI_API_KEY)
PROMPT = PROMPT_PATH.read_text(encoding="utf-8")

# История хранится в памяти процесса и очищается при перезапуске бота.
# Для учебного прототипа это упрощённое, непостоянное хранилище.
user_history = {}


def generate_answer(user_id: str, message: str) -> str:
    history = user_history.setdefault(user_id, [])
    history.append({"role": "user", "content": message})
    history = history[-12:]

    response = client.responses.create(
        model=OPENAI_MODEL,
        instructions=PROMPT,
        input=history,
    )
    answer = response.output_text

    history.append({"role": "assistant", "content": answer})
    user_history[user_id] = history[-12:]
    return answer


async def ask_ai(user_id: str, message: str) -> str:
    return await asyncio.to_thread(generate_answer, user_id, message)
