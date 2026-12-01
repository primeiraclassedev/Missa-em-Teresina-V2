import asyncio
from telegram import Bot, Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from django.conf import settings

import os
import django

# Ajuste o caminho do seu settings
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "horariodemissa.settings")
django.setup()

async def start(update: Update, context):
    await update.message.reply_text(
        f"Olá {update.effective_user.first_name}! Envie sua localização para encontrar missas próximas."
    )

async def echo(update: Update, context):
    await update.message.reply_text("Recebi sua mensagem!")

async def main():
    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), echo))

    print("Bot rodando em polling...")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())