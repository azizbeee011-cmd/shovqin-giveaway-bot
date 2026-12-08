
import os
import random
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

participants = set()

async def count_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if user and not user.is_bot:
        participants.add(user.id)

async def choose_winner(app):
    global participants

    while True:
        await asyncio.sleep(7200)

        if participants:
            winner_id = random.choice(list(participants))
            participants.clear()

            try:
                chat_ids = list(app.bot_data.get("groups", []))
                for chat_id in chat_ids:
                    await app.bot.send_message(
                        chat_id=chat_id,
                        text=f"🎉 TABRIKLAYMIZ!\n\n"
                             f"🏆 G‘olib: {winner_id}\n"
                             f"🎁 Siz Shovqin Giveaway g‘olibisiz!"
                    )
            except Exception as e:
                print(e)

async def save_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    groups = context.application.bot_data.setdefault("groups", set())
    groups.add(chat_id)
    await count_messages(update, context)

async def post_init(app):
    app.create_task(choose_winner(app))

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN kiritilmagan")

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(
        MessageHandler(filters.ALL, save_group)
    )

    app.run_polling()

if __name__ == "__main__":
    main()
