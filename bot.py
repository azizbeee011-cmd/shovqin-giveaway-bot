
import os
import time
import sqlite3
import logging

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
STARTED_AT = time.monotonic()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

LANGUAGES = {
    "uz": "🇺🇿 O‘zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
    "tr": "🇹🇷 Türkçe",
}

TEXTS = {
    "uz": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Shovqin Giveaway botiga xush kelibsiz!\n\n"
            "💬 Savol va mulohazalar: @Azizov_11"
        ),
        "choose": "🌐 Iltimos, tilni tanlang:",
        "selected": "✅ Til o‘zgartirildi!",
        "about": (
            "🎁 KONKURS HAQIDA\n\n"
            "⏰ Har 4 soatda 3-xabar muallifi g‘olib bo‘ladi!\n\n"
            "@Azizov_11"
        ),
        "stats": "👥 Bot foydalanuvchilari: {count}",
        "settings": "⚙️ Sozlamalar bo‘limi",
        "about_btn": "🎁 Konkurs haqida",
        "stats_btn": "👥 Statistika",
        "settings_btn": "⚙️ Sozlamalar",
        "language_btn": "🌐 Tilni o‘zgartirish",
        "back": "🔙 Orqaga",
        "gift_btn": "🧸 Ayiqcha haqida",
        "gift_info": "🧸 Faqat 15 ⭐ lik sovg‘alar tekshiriladi.",
        "winner": (
            "🎉 Tabriklaymiz! 🎁\n"
            "Siz @Azizov_11 tomonidan Ayiqcha 🧸 yutib oldingiz!\n\n"
            "✅ Sovg‘a amalda.\n"
            "💬 Savol va mulohazalar: @Azizov_11\n\n"
            "‼️ Chatda xabarlar yozing va siz ham ayiqcha "
            "yutib olish imkoniyatiga ega bo‘ling! 🧸\n\n"
            "✅ Bu yerda sizning reklamangiz bo‘lishi mumkin edi ✅"
        ),
    },
    "ru": {
        "welcome": "💙 SHOVQIN GIVEAWAY\n\n🎁 Добро пожаловать!\n\n@Azizov_11",
        "choose": "🌐 Выберите язык:",
        "selected": "✅ Язык изменён!",
        "about": "🎁 О КОНКУРСЕ\n\n⏰ Каждые 4 часа побеждает автор третьего сообщения!",
        "stats": "👥 Пользователей бота: {count}",
        "settings": "⚙️ Настройки",
        "about_btn": "🎁 О конкурсе",
        "stats_btn": "👥 Статистика",
        "settings_btn": "⚙️ Настройки",
        "language_btn": "🌐 Изменить язык",
        "back": "🔙 Назад",
        "gift_btn": "🧸 О мишке",
        "gift_info": "🧸 Проверяются только подарки за 15 ⭐.",
        "winner": "🎉 Поздравляем! Вы выиграли Мишку 🧸 от @Azizov_11!",
    },
    "en": {
        "welcome": "💙 SHOVQIN GIVEAWAY\n\n🎁 Welcome!\n\n@Azizov_11",
        "choose": "🌐 Choose your language:",
        "selected": "✅ Language changed!",
        "about": "🎁 ABOUT THE GIVEAWAY\n\n⏰ The third message author wins every 4 hours!",
        "stats": "👥 Total users: {count}",
        "settings": "⚙️ Settings",
        "about_btn": "🎁 About giveaway",
        "stats_btn": "👥 Statistics",
        "settings_btn": "⚙️ Settings",
        "language_btn": "🌐 Change language",
        "back": "🔙 Back",
        "gift_btn": "🧸 About teddy bear",
        "gift_info": "🧸 Only 15 ⭐ gifts are checked.",
        "winner": "🎉 Congratulations! You won a Teddy Bear 🧸!",
    },
    "tr": {
        "welcome": "💙 SHOVQIN GIVEAWAY\n\n🎁 Hoş geldiniz!\n\n@Azizov_11",
        "choose": "🌐 Dilinizi seçin:",
        "selected": "✅ Dil değiştirildi!",
        "about": "🎁 ÇEKİLİŞ HAKKINDA\n\n⏰ Her 4 saatte üçüncü mesajın sahibi kazanır!",
        "stats": "👥 Kullanıcı sayısı: {count}",
        "settings": "⚙️ Ayarlar",
        "about_btn": "🎁 Çekiliş hakkında",
        "stats_btn": "👥 İstatistikler",
        "settings_btn": "⚙️ Ayarlar",
        "language_btn": "🌐 Dili değiştir",
        "back": "🔙 Geri",
        "gift_btn": "🧸 Ayıcık hakkında",
        "gift_info": "🧸 Yalnızca 15 ⭐ hediyeler kontrol edilir.",
        "winner": "🎉 Tebrikler! Bir ayıcık kazandınız! 🧸",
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
            "SELECT lang FROM users WHERE user_id=?",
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
            "UPDATE users SET lang=? WHERE user_id=?",
            (lang, user_id)
        )
        conn.commit()


def user_count():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


# KEYBOARDS

def language_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
        ],
        [
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr"),
        ],
    ])


def main_keyboard(lang):
    t = TEXTS[lang]

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t["about_btn"], callback_data="about"),
            InlineKeyboardButton(t["stats_btn"], callback_data="stats"),
        ],
        [
            InlineKeyboardButton(t["gift_btn"], callback_data="gift_info"),
        ],
        [
            InlineKeyboardButton(t["settings_btn"], callback_data="settings"),
        ],
        [
            InlineKeyboardButton(t["language_btn"], callback_data="change_language"),
        ],
    ])


def back_keyboard(lang):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(TEXTS[lang]["back"], callback_data="home")
    ]])


def settings_keyboard(lang):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                TEXTS[lang]["language_btn"],
                callback_data="change_language"
            )
        ],
        [
            InlineKeyboardButton(
                TEXTS[lang]["back"],
                callback_data="home"
            )
        ],
    ])


# START

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id)

    lang = get_lang(user.id)

    if lang is None:
        await update.message.reply_text(
            "🌐 Iltimos, tilni tanlang / Пожалуйста, выберите язык:",
            reply_markup=language_keyboard()
        )
        return

    await update.message.reply_text(
        TEXTS[lang]["welcome"],
        reply_markup=main_keyboard(lang)
    )


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id)
    lang = get_lang(user.id) or "uz"

    await update.message.reply_text(
        TEXTS[lang]["choose"],
        reply_markup=language_keyboard()
    )


# GIFT CHECK: ONLY 15 STARS

async def giftcheck(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        gifts = await context.bot.get_available_gifts()

        found = []

        for gift in gifts.gifts:
            if gift.star_count == 15:
                emoji = getattr(gift.sticker, "emoji", "❓")
                found.append(
                    f"🎁 Emoji: {emoji}\n"
                    f"🆔 ID: {gift.id}\n"
                    f"⭐ Narxi: {gift.star_count}"
                )

        if not found:
            await update.message.reply_text(
                "15 ⭐ lik sovg‘alar topilmadi."
            )
            return

        await update.message.reply_text(
            "🧸 FAQAT 15 ⭐ LI SOVG‘ALAR:\n\n"
            + "\n\n".join(found)
        )

    except Exception:
        logger.exception("Gift check failed")
        await update.message.reply_text(
            "❌ Sovg‘alarni tekshirishda xatolik."
        )


# CALLBACKS

async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            TEXTS[lang]["selected"] + "\n\n" + TEXTS[lang]["welcome"],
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

    elif data == "gift_info":
        await query.edit_message_text(
            t["gift_info"],
            reply_markup=back_keyboard(lang)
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


# GIVEAWAY

async def collect_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not user or user.is_bot:
        return

    if chat.type not in ("group", "supergroup"):
        return

    if not message.text:
        return

    chats = context.application.bot_data.setdefault("chats", {})
    now = time.monotonic()

    if chat.id not in chats:
        chats[chat.id] = {
            "deadline": STARTED_AT + WAIT_TIME,
            "count": 0,
        }

    state = chats[chat.id]

    if now < state["deadline"]:
        return

    state["count"] += 1

    if state["count"] < 3:
        return

    lang = get_lang(user.id) or "uz"

    try:
        await message.reply_text(TEXTS[lang]["winner"])

        chats[chat.id] = {
            "deadline": now + WAIT_TIME,
            "count": 0,
        }

    except Exception:
        logger.exception("Winner message error")
        state["count"] = 2


# MAIN

def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    init_db()

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.bot_data["chats"] = {}

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("language", language_command))
    app.add_handler(CommandHandler("giftcheck", giftcheck))

    app.add_handler(
        CallbackQueryHandler(
            callbacks,
            pattern=r"^(lang_(uz|ru|en|tr)|about|stats|settings|gift_info|change_language|home)$"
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


 