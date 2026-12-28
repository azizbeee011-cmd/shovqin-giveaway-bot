
import os
import time
import sqlite3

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

# VAQTINCHA TEST REJIMI
WAIT_TIME = 10
STARTED_AT = time.monotonic()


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
            "💬 Savol va mulohazalar uchun:\n"
            "@Azizov_11"
        ),
        "choose": "🌐 Iltimos, tilni tanlang:",
        "selected": "✅ Til o‘zgartirildi!",
        "about": (
            "🤖 SHOVQIN BOT — BOT HAQIDA TO‘LIQ MA'LUMOT\n\n"
            "👤 Ushbu bot @Azizov_11 tomonidan yaratilgan.\n\n"
            "📌 Bot nima vazifani bajaradi?\n\n"
            "Shovqin bot — Telegram guruhlari uchun maxsus yaratilgan konkurs boti.\n\n"
            "⚙️ Bot qanday ishlaydi?\n\n"
            "1️⃣ Bot guruhga qo‘shilib, kerakli admin huquqlari beriladi.\n\n"
            "2️⃣ Bot har 10 sekundda bitta g‘olibni aniqlaydi.\n\n"
            "3️⃣ Muddat tugagach, guruhda birinchi bo‘lib yozilgan mos xabar egasi g‘olib hisoblanadi.\n\n"
            "4️⃣ Bot g‘olibning xabariga javob beradi va uni tabriklaydi.\n\n"
            "5️⃣ G‘olibning xabari avtomatik tarzda PIN qilinadi.\n\n"
            "6️⃣ Shundan so‘ng yangi 10 sekundlik bosqich boshlanadi.\n\n"
            "7️⃣ Sovg‘ani guruh egasi yoki sponsori taqdim etadi.\n\n"
            "🎁 Sovrin: Ayiqcha 🧸\n\n"
            "❗ Eslatma: Botning to‘g‘ri ishlashi uchun unga guruhda kerakli admin huquqlarini berish lozim.\n\n"
            "🔥 Guruhingizda faollikni oshiring va Ayiqcha yutib olish imkoniyatiga ega bo‘ling!\n\n"
            "SHOVQIN BOT — faollik va sovg‘alar bir joyda!"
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
        "change_language": "🌐 Tilni o‘zgartirish",
        "winner": (
            "🎉 Tabriklaymiz! 🎁\n"
            "Siz Ayiqcha 🧸 yutib oldingiz!\n\n"
            "✅ Sovg‘a amalda.\n"
            "💬 Savol va mulohazalar va takliflar uchun: @Azizov_11\n\n"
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
            "⏰ Каждые 10 секунд определяется один победитель.\n"
            "Первое подходящее сообщение после окончания интервала побеждает.\n\n"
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
        "change_language": "🌐 Изменить язык",
        "winner": (
            "🎉 Поздравляем! 🎁\n"
            "Вы выиграли Мишку 🧸!\n\n"
            "✅ Подарок действителен.\n"
            "💬 Вопросы и предложения: @Azizov_11\n\n"
            "‼️ Пишите сообщения в чате, и у вас тоже "
            "появится возможность выиграть мишку! 🧸\n\n"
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
            "⏰ One winner is selected every 10 seconds.\n"
            "The first eligible message after the interval wins.\n\n"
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
        "change_language": "🌐 Change language",
        "winner": (
            "🎉 Congratulations! 🎁\n"
            "You won a Teddy Bear 🧸!\n\n"
            "✅ Your gift is confirmed.\n"
            "💬 Questions and suggestions: @Azizov_11\n\n"
            "‼️ Send messages in the chat for a chance "
            "to win a teddy bear! 🧸\n\n"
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
            "⏰ Her 10 saniyede bir kazanan belirlenir.\n"
            "Süre bittikten sonraki ilk uygun mesajın sahibi kazanır.\n\n"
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
        "change_language": "🌐 Dili değiştir",
        "winner": (
            "🎉 Tebrikler! 🎁\n"
            "Bir Ayıcık 🧸 kazandınız!\n\n"
            "✅ Hediyeniz onaylandı.\n"
            "💬 Sorular ve öneriler: @Azizov_11\n\n"
            "‼️ Sohbette mesajlar yazın ve siz de "
            "oyuncak ayı kazanma şansı yakalayın! 🧸\n\n"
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
                t["change_language"],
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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            TEXTS[lang]["selected"] + "\n\n" +
            TEXTS[lang]["welcome"],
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

    chats = context.application.bot_data.setdefault(
        "chats", {}
    )

    now = time.monotonic()

    if chat.id not in chats:
        chats[chat.id] = {
            "deadline": STARTED_AT + WAIT_TIME,
        }

    state = chats[chat.id]

    # Muddat tugamagan bo‘lsa, kutamiz
    if now < state["deadline"]:
        return

    lang = get_lang(user.id) or "uz"

    try:
        # Birinchi mos xabar egasi g‘olib
        await message.reply_text(
            TEXTS[lang]["winner"]
        )

        # G‘olibning aynan o‘z xabarini PIN qilish
        try:
            await message.pin()
        except Exception as pin_error:
            print("PIN error:", pin_error)

        # Keyingi bosqich boshlanadi
        chats[chat.id] = {
            "deadline": time.monotonic() + WAIT_TIME,
        }

    except Exception as error:
        print("Winner message error:", error)


# MAIN

def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    init_db()

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.bot_data["chats"] = {}

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("language", language_command))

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
