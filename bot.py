
import os
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

WAIT_TIME = 4 * 60 * 60
STARTED_AT = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎁 Shovqin Giveaway botiga xush kelibsiz!\n\n"
        "⏰ Har 4 soatda 1 nafar g'olib aniqlanadi!\n"
        "🏆 Har davrda 3-xabar egasi g'olib bo'ladi!"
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

    chats = context.application.bot_data["chats"]
    now = asyncio.get_running_loop().time()

    if chat.id not in chats:
        chats[chat.id] = {
            "deadline": STARTED_AT + WAIT_TIME,
            "count": 0
        }

    state = chats[chat.id]

    # 4 soat hali tugamagan bo'lsa, xabar sanalmaydi
    if now < state["deadline"]:
        return

    state["count"] += 1

    print(
        f"{chat.title}: {state['count']}-xabar"
    )

    # Faqat 3-xabar egasi g'olib
    if state["count"] != 3:
        return

    text = (
        "🎉 Tabriklaymiz!\n\n"
        "🎁 Sen @Azizov_11 tomonidan Ayiqcha 🧸 yutib olding!\n\n"
        "✅ Sovg‘a amalda.\n\n"
        "🚨 Chatda faol bo‘ling va siz ham shunday "
        "sovg‘alarni yutib olish imkoniyatiga ega bo‘ling!"
    )

    try:
        await msg.reply_text(text)

        print(f"G'olib: {user.full_name}")

        # Keyingi 4 soatlik davr boshlanadi
        state["count"] = 0
        state["deadline"] = now + WAIT_TIME

    except Exception as e:
        print(f"Xabar yuborishda xato: {e}")
        state["count"] = 2


async def post_init(app):
    global STARTED_AT

    STARTED_AT = asyncio.get_running_loop().time()
    app.bot_data["chats"] = {}

    print("Shovqin Giveaway bot ishga tushdi!")


def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            collect_messages
        )
    )

    app.run_polling()


if __name__ == "__main__":
    main()
