from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from telegram.request import HTTPXRequest

from config import TELEGRAM_BOT_TOKEN, OPENAI_API_KEY
from ai import ask_ai, user_history

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я SDD-консультант.\n\n"
        "Я помогу тебе:\n"
        "1. Разобраться в SDD.\n"
        "2. Создать спецификацию.\n"
        "3. Составить критерии приёмки.\n"
        "4. Подготовить тест-кейсы.\n"
        "5. Найти и исправить ошибки.\n\n"
        "Напиши свой вопрос!"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Я учебный SDD-консультант.\n\n"
        "Отправь мне идею проекта или задай вопрос "
        "по Spec-Driven Development.\n\n"
        "Команды:\n"
        "/start — начало работы\n"
        "/help — помощь\n"
        "/reset — очистить историю диалога"
    )

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    user_history.pop(user_id, None)

    await update.message.reply_text(
        "История диалога очищена. Начнём заново!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    message = update.message.text

    try:
        answer = await ask_ai(user_id, message)

        for i in range(0, len(answer), 4000):
            await update.message.reply_text(
                answer[i:i + 4000],
                read_timeout=60,
                write_timeout=60,
                connect_timeout=30
            )

    except Exception as error:
        print(f"Ошибка OpenAI или Telegram: {error}")

        try:
            await update.message.reply_text(
                "Не удалось получить ответ от модели. "
                "Проверь доступность API и настройки ключа, затем попробуй ещё раз."
            )
        except Exception as telegram_error:
            print(f"Ошибка отправки сообщения: {telegram_error}")

def main():
    if not TELEGRAM_BOT_TOKEN or not OPENAI_API_KEY:
        raise ValueError("Не заполнены ключи в файле .env")

    request = HTTPXRequest(
        connection_pool_size=10,
        connect_timeout=30,
        read_timeout=60,
        write_timeout=60,
        pool_timeout=30
    )

    app = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .request(request)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("SDD-консультант запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()