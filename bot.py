
import os
import sqlite3
import asyncio

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_PATH = os.getenv("DB_PATH", "shovqin.db")

WAIT_TIME = 4 * 60 * 60

LANGUAGES = {
    "uz": "🇺🇿 O‘zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
    "tr": "🇹🇷 Türkçe",
}


# ALL TEXTS

TEXTS = {
    "uz": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Shovqin Giveaway botiga xush kelibsiz!\n\n"
            "💬 Savol va mulohazalar uchun:\n"
            "@Azizov_11"
        ),
        "choose": "🌐 Iltimos, tilni tanlang:",
        "selected": "✅ Til o‘zgartirildi!",
        "about": (
            "🎁 KONKURS HAQIDA\n\n"
            "⏰ Har 4 soatda 1 nafar g‘olib aniqlanadi!\n\n"
            "💬 Savol va mulohazalar uchun:\n"
            "@Azizov_11"
        ),
        "stats": (
            "👥 Botimizdan foydalangan "
            "foydalanuvchilar soni: {count}"
        ),
        "settings": "⚙️ Sozlamalar bo‘limi",
        "about_btn": "🎁 Konkurs haqida",
        "stats_btn": "👥 Statistika",
        "settings_btn": "⚙️ Sozlamalar",
        "language_btn": "🌐 Tilni o‘zgartirish",
        "back": "🔙 Orqaga",

        "winner": (
            "🎉 Tabriklaymiz! 🎁\n"
            "Siz @Azizov_11 tomonidan Ayiqcha 🧸 yutib oldingiz!\n\n"
            "✅ Sovg‘a amalda.\n"
            "💬 Savol va mulohazalar uchun: @Azizov_11\n\n"
            "‼️ Chatda xabarlar yozing va siz ham ayiqcha "
            "yutib olish imkoniyatiga ega bo‘ling! 🧸\n\n"
            "✅ Bu yerda sizning reklamangiz bo‘lishi mumkin edi ✅"
        ),
    },

    "ru": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Добро пожаловать в Shovqin Giveaway!\n\n"
            "💬 Вопросы и предложения:\n"
            "@Azizov_11"
        ),
        "choose": "🌐 Пожалуйста, выберите язык:",
        "selected": "✅ Язык изменён!",
        "about": (
            "🎁 О КОНКУРСЕ\n\n"
            "⏰ Каждые 4 часа определяется 1 победитель!\n\n"
            "💬 Вопросы и предложения:\n"
            "@Azizov_11"
        ),
        "stats": "👥 Количество пользователей бота: {count}",
        "settings": "⚙️ Раздел настроек",
        "about_btn": "🎁 О конкурсе",
        "stats_btn": "👥 Статистика",
        "settings_btn": "⚙️ Настройки",
        "language_btn": "🌐 Изменить язык",
        "back": "🔙 Назад",

        "winner": (
            "🎉 Поздравляем! 🎁\n"
            "Вы выиграли Мишку 🧸 от @Azizov_11!\n\n"
            "✅ Подарок действителен.\n"
            "💬 Вопросы и предложения: @Azizov_11\n\n"
            "‼️ Пишите сообщения в чате, и у вас тоже "
            "появится возможность выиграть Мишку! 🧸\n\n"
            "✅ Здесь могла быть ваша реклама ✅"
        ),
    },

    "en": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Welcome to Shovqin Giveaway!\n\n"
            "💬 Questions and suggestions:\n"
            "@Azizov_11"
        ),
        "choose": "🌐 Please choose your language:",
        "selected": "✅ Language changed!",
        "about": (
            "🎁 ABOUT THE GIVEAWAY\n\n"
            "⏰ 1 winner is determined every 4 hours!\n\n"
            "💬 Questions and suggestions:\n"
            "@Azizov_11"
        ),
        "stats": "👥 Total bot users: {count}",
        "settings": "⚙️ Settings section",
        "about_btn": "🎁 About giveaway",
        "stats_btn": "👥 Statistics",
        "settings_btn": "⚙️ Settings",
        "language_btn": "🌐 Change language",
        "back": "🔙 Back",

        "winner": (
            "🎉 Congratulations! 🎁\n"
            "You won a Teddy Bear 🧸 from @Azizov_11!\n\n"
            "✅ Your gift is confirmed.\n"
            "💬 Questions and suggestions: @Azizov_11\n\n"
            "‼️ Send messages in the chat for a chance "
            "to win a Teddy Bear too! 🧸\n\n"
            "✅ Your advertisement could be here ✅"
        ),
    },

    "tr": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Shovqin Giveaway botuna hoş geldiniz!\n\n"
            "💬 Sorular ve öneriler:\n"
            "@Azizov_11"
        ),
        "choose": "🌐 Lütfen dilinizi seçin:",
        "selected": "✅ Dil değiştirildi!",
        "about": (
            "🎁 ÇEKİLİŞ HAKKINDA\n\n"
            "⏰ Her 4 saatte 1 kazanan belirlenir!\n\n"
            "💬 Sorular ve öneriler:\n"
            "@Azizov_11"
        ),
        "stats": "👥 Bot kullanıcılarının sayısı: {count}",
        "settings": "⚙️ Ayarlar bölümü",
        "about_btn": "🎁 Çekiliş hakkında",
        "stats_btn": "👥 İstatistikler",
        "settings_btn": "⚙️ Ayarlar",
        "language_btn": "🌐 Dili değiştir",
        "back": "🔙 Geri",

        "winner": (
            "🎉 Tebrikler! 🎁\n"
            "@Azizov_11 tarafından bir Ayıcık 🧸 kazandınız!\n\n"
            "✅ Hediyeniz onaylandı.\n"
            "💬 Sorular ve öneriler: @Azizov_11\n\n"
            "‼️ Sohbette mesajlar yazın ve siz de "
            "Ayıcık kazanma şansı yakalayın! 🧸\n\n"
            "✅ Burada reklamınız olabilirdi ✅"
        ),
    },
}


# DATABASE

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                lang TEXT DEFAULT NULL
            )
        """)
        conn.commit()


def save_user(user_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        conn.commit()


def get_lang(user_id):
    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute(
            "SELECT lang FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()

    if result and result[0] in LANGUAGES:
        return result[0]

    return None


def set_lang(user_id, lang):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        conn.execute(
            "UPDATE users SET lang = ? WHERE user_id = ?",
            (lang, user_id)
        )
        conn.commit()


def user_count():
    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()

    return result[0]


# KEYBOARDS

def language_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🇺🇿 O‘zbekcha",
                callback_data="lang_uz"
            ),
            InlineKeyboardButton(
                "🇷🇺 Русский",
                callback_data="lang_ru"
            ),
        ],
        [
            InlineKeyboardButton(
                "🇬🇧 English",
                callback_data="lang_en"
            ),
            InlineKeyboardButton(
                "🇹🇷 Türkçe",
                callback_data="lang_tr"
            ),
        ],
    ])


def main_keyboard(lang):
    t = TEXTS[lang]

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                t["about_btn"],
                callback_data="about"
            ),
            InlineKeyboardButton(
                t["stats_btn"],
                callback_data="stats"
            ),
        ],
        [
            InlineKeyboardButton(
                t["settings_btn"],
                callback_data="settings"
            ),
        ],
        [
            InlineKeyboardButton(
                t["language_btn"],
                callback_data="change_language"
            ),
        ],
    ])


def settings_keyboard(lang):
    t = TEXTS[lang]

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                t["language_btn"],
                callback_data="change_language"
            )
        ],
        [
            InlineKeyboardButton(
                t["back"],
                callback_data="home"
            )
        ],
    ])


def back_keyboard(lang):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                TEXTS[lang]["back"],
                callback_data="home"
            )
        ]
    ])


# START

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    save_user(user.id)

    lang = get_lang(user.id)

    if lang is None:
        await update.message.reply_text(
            "🌐 Iltimos, tilni tanlang / "
            "Пожалуйста, выберите язык:",
            reply_markup=language_keyboard()
        )
        return

    await update.message.reply_text(
        TEXTS[lang]["welcome"],
        reply_markup=main_keyboard(lang)
    )


# LANGUAGE COMMAND

async def language_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    save_user(user.id)

    lang = get_lang(user.id) or "uz"

    await update.message.reply_text(
        TEXTS[lang]["choose"],
        reply_markup=language_keyboard()
    )


# CALLBACKS

async def callbacks(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    save_user(user_id)

    if data.startswith("lang_"):
        lang = data.replace("lang_", "")

        if lang not in LANGUAGES:
            return

        set_lang(user_id, lang)

        await query.edit_message_text(
            TEXTS[lang]["selected"]
            + "\n\n"
            + TEXTS[lang]["welcome"],
            reply_markup=main_keyboard(lang)
        )
        return

    lang = get_lang(user_id) or "uz"
    t = TEXTS[lang]

    if data == "about":
        await query.edit_message_text(
            t["about"],
            reply_markup=back_keyboard(lang)
        )

    elif data == "stats":
        await query.edit_message_text(
            t["stats"].format(count=user_count()),
            reply_markup=back_keyboard(lang)
        )

    elif data == "settings":
        await query.edit_message_text(
            t["settings"],
            reply_markup=settings_keyboard(lang)
        )

    elif data == "change_language":
        await query.edit_message_text(
            t["choose"],
            reply_markup=language_keyboard()
        )

    elif data == "home":
        await query.edit_message_text(
            t["welcome"],
            reply_markup=main_keyboard(lang)
        )


# GIVEAWAY SYSTEM

async def announce_winner(application, chat_id, first_message):
    if not first_message:
        return

    message_id, user_id = first_message
    lang = get_lang(user_id) or "uz"

    try:
        # Tabrik g'olibning xabariga reply bo'ladi
        sent_message = await application.bot.send_message(
            chat_id=chat_id,
            text=TEXTS[lang]["winner"],
            reply_to_message_id=message_id
        )

        print("G'olib aniqlandi:", user_id, message_id)

    except Exception as error:
        print("Winner message error:", error)
        return

    try:
        # FAQAT BOTNING TABRIK XABARI PIN QILINADI
        await application.bot.pin_chat_message(
            chat_id=chat_id,
            message_id=sent_message.message_id,
            disable_notification=True
        )

        print(
            "Botning tabrik xabari PIN qilindi:",
            sent_message.message_id
        )

    except Exception as error:
        print("PIN error:", error)


async def chat_cycle(application, chat_id):
    chats = application.bot_data["chats"]

    while True:
        state = chats.get(chat_id)

        if not state:
            return

        async with state["lock"]:
            deadline = state["deadline"]
            remaining = (
                deadline - asyncio.get_running_loop().time()
            )

        await asyncio.sleep(max(0, remaining))

        async with state["lock"]:
            now = asyncio.get_running_loop().time()

            if now < state["deadline"]:
                continue

            first_message = state["first_message"]

            # Yangi 4 soatlik davr
            state["first_message"] = None
            state["deadline"] = now + WAIT_TIME

        if first_message:
            await announce_winner(
                application,
                chat_id,
                first_message
            )
        else:
            print(
                "Bu 4 soat ichida xabar yozilmadi:",
                chat_id
            )


async def collect_messages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not user or user.is_bot:
        return

    if chat.type not in ("group", "supergroup"):
        return

    if not message.text:
        return

    if message.text.startswith("/"):
        return

    chats = context.application.bot_data["chats"]
    loop = asyncio.get_running_loop()

    if chat.id not in chats:
        chats[chat.id] = {
            "first_message": None,
            "deadline": loop.time() + WAIT_TIME,
            "lock": asyncio.Lock(),
            "task": None,
        }

        chats[chat.id]["task"] = asyncio.create_task(
            chat_cycle(context.application, chat.id)
        )

    state = chats[chat.id]
    expired_winner = None

    async with state["lock"]:
        now = loop.time()

        if now >= state["deadline"]:
            expired_winner = state["first_message"]

            # Yangi davrning birinchi xabari
            state["first_message"] = (
                message.message_id,
                user.id
            )
            state["deadline"] = now + WAIT_TIME

            print("Yangi davr boshlandi:", user.id)

        elif state["first_message"] is None:
            state["first_message"] = (
                message.message_id,
                user.id
            )

            print(
                "Birinchi xabar saqlandi:",
                user.id,
                message.message_id
            )

    if expired_winner:
        await announce_winner(
            context.application,
            chat.id,
            expired_winner
        )


# MAIN

def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    init_db()

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.bot_data["chats"] = {}

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("language", language_command)
    )

    app.add_handler(
        CallbackQueryHandler(
            callbacks,
            pattern=r"^(lang_(uz|ru|en|tr)|about|stats|settings|change_language|home)$"
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT
            & ~filters.COMMAND
            & (
                filters.ChatType.GROUP
                | filters.ChatType.SUPERGROUP
            ),
            collect_messages
        )
    )

    print("SHOVQIN GIVEAWAY BOT ISHGA TUSHDI!")

    app.run_polling()


if __name__ == "__main__":
    main()
