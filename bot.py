

import os
import asyncio

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

WAIT_TIME = 4 * 60 * 60
STARTED_AT = None

LANGUAGES = {
    "uz": {
        "name": "🇺🇿 O‘zbekcha",
        "welcome": (
            "🎁 Shovqin Giveaway botiga xush kelibsiz!\n\n"
            "⏰ Har 4 soatda 1 nafar g'olib aniqlanadi!\n"
            "🏆 Har davrda 3-xabar egasi g'olib bo'ladi!"
        ),
        "winner": (
            "🎉 Tabriklaymiz!\n\n"
            "🎁 Sen @Azizov_11 tomonidan Ayiqcha 🧸 yutib olding!\n\n"
            "✅ Sovg‘a amalda.\n\n"
            "🚨 Chatda faol bo‘ling va siz ham shunday "
            "sovg‘alarni yutib olish imkoniyatiga ega bo‘ling!"
        ),
        "change": "🌐 Tilni o‘zgartirish",
        "selected": "✅ Til o‘zbek tiliga o‘zgartirildi!"
    },

    "ru": {
        "name": "🇷🇺 Русский",
        "welcome": (
            "🎁 Добро пожаловать в Shovqin Giveaway!\n\n"
            "⏰ Каждые 4 часа определяется 1 победитель!\n"
            "🏆 Побеждает автор третьего сообщения каждого периода!"
        ),
        "winner": (
            "🎉 Поздравляем!\n\n"
            "🎁 Ты выиграл Мишку 🧸 от @Azizov_11!\n\n"
            "✅ Подарок действителен.\n\n"
            "🚨 Будь активным в чате и получай шанс выиграть подарки!"
        ),
        "change": "🌐 Изменить язык",
        "selected": "✅ Язык изменён на русский!"
    },

    "en": {
        "name": "🇬🇧 English",
        "welcome": (
            "🎁 Welcome to Shovqin Giveaway!\n\n"
            "⏰ One winner is selected every 4 hours!\n"
            "🏆 The author of the third message wins each round!"
        ),
        "winner": (
            "🎉 Congratulations!\n\n"
            "🎁 You won a Teddy Bear 🧸 from @Azizov_11!\n\n"
            "✅ The gift is confirmed.\n\n"
            "🚨 Stay active in the chat for a chance to win gifts!"
        ),
        "change": "🌐 Change language",
        "selected": "✅ Language changed to English!"
    },

    "tr": {
        "name": "🇹🇷 Türkçe",
        "welcome": (
            "🎁 Shovqin Giveaway'e hoş geldiniz!\n\n"
            "⏰ Her 4 saatte 1 kazanan belirlenir!\n"
            "🏆 Her turda üçüncü mesajın sahibi kazanır!"
        ),
        "winner": (
            "🎉 Tebrikler!\n\n"
            "🎁 @Azizov_11 tarafından bir Ayıcık 🧸 kazandın!\n\n"
            "✅ Hediye onaylandı.\n\n"
            "🚨 Sohbette aktif ol ve hediye kazanma şansını yakala!"
        ),
        "change": "🌐 Dili değiştir",
        "selected": "✅ Dil Türkçe olarak değiştirildi!"
    }
}


def language_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
        ],
        [
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr"),
        ]
    ])


def main_keyboard(lang):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                LANGUAGES[lang]["change"],
                callback_data="change_language"
            )
        ]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = context.user_data.get("lang", "uz")

    await update.effective_message.reply_text(
        "🌍 Tilni tanlang / Choose your language:",
        reply_markup=language_keyboard()
    )


async def language_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.effective_message.reply_text(
        "🌍 Tilni tanlang:",
        reply_markup=language_keyboard()
    )


async def language_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    if query.data == "change_language":
        await query.edit_message_text(
            "🌍 Tilni tanlang / Choose your language:",
            reply_markup=language_keyboard()
        )
        return

    lang = query.data.replace("lang_", "")

    if lang not in LANGUAGES:
        return

    context.user_data["lang"] = lang

    await query.edit_message_text(
        LANGUAGES[lang]["selected"]
        + "\n\n"
        + LANGUAGES[lang]["welcome"],
        reply_markup=main_keyboard(lang)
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

    if now < state["deadline"]:
        return

    state["count"] += 1

    print(f"{chat.title}: {state['count']}-xabar")

    if state["count"] != 3:
        return

    lang = context.application.user_data[user.id].get("lang", "uz")

    winner_text = LANGUAGES[lang]["winner"]

    try:
        await msg.reply_text(winner_text)

        print(f"G'olib: {user.full_name}")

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
    app.add_handler(CommandHandler("language", language_command))

    app.add_handler(
        CallbackQueryHandler(
            language_callback,
            pattern="^(lang_|change_language)"
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            collect_messages
        )
    )

    app.run_polling()


if __name__ == "__main__":
    main()
