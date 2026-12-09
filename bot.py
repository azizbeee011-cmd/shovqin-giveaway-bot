
import os
import asyncio
import random
from collections import defaultdict

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

messages = defaultdict(list)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎁 Shovqin Giveaway botiga xush kelibsiz!\n"
        "Har 24 soatda 3 nafar g'olib aniqlanadi!"
    )


async def collect_messages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    chat = update.effective_chat
    user = update.effective_user
    msg = update.effective_message

    if not chat or chat.type not in ("group", "supergroup"):
        return

    if not user or user.is_bot or not msg or not msg.text:
        return

    messages[chat.id].append({
        "user_id": user.id,
        "name": user.full_name,
        "text": msg.text
    })


async def daily_giveaway(app):
    while True:
        await asyncio.sleep(86400)

        for chat_id, entries in list(messages.items()):
            if not entries:
                continue

            remaining = entries.copy()
            winners = []

            while remaining and len(winners) < 3:
                selected = random.choice(remaining)
                winner_id = selected["user_id"]

                winners.append(selected)

                remaining = [
                    item for item in remaining
                    if item["user_id"] != winner_id
                ]

            result = "🎉 <b>SHOVQIN GIVEAWAY!</b>\n\n"
            result += "🏆 Bugungi g'oliblar:\n\n"

            for i, winner in enumerate(winners, 1):
                result += (
                    f"{i}. "
                    f"<a href='tg://user?id={winner['user_id']}'>"
                    f"{winner['name']}</a>\n"
                )

            result += "\n🎁 Barchani tabriklaymiz!"

            await app.bot.send_message(
                chat_id=chat_id,
                text=result,
                parse_mode=ParseMode.HTML
            )

            messages[chat_id] = []


async def post_init(app):
    app.bot_data["giveaway_task"] = asyncio.create_task(
        daily_giveaway(app)
    )


async def post_shutdown(app):
    task = app.bot_data.get("giveaway_task")
    if task:
        task.cancel()


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            collect_messages
        )
    )

    print("Shovqin Giveaway bot ishga tushdi!")

    app.run_polling()


if __name__ == "__main__":
    main()
