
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

# Vaqtinchalik reklama rejimi: 10 sekund
# Keyinchalik 4 soatga qaytaramiz.
WAIT_TIME = 10

# Ayiqcha rasmi
WINNER_IMAGE_PATH = os.getenv(
    "WINNER_IMAGE_PATH",
    "winner.png"
)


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
            "Shovqin bot — Telegram guruhlari uchun "
            "maxsus yaratilgan konkurs boti.\n\n"
            "⚙️ Bot qanday ishlaydi?\n\n"
            "1️⃣ Bot guruhga qo‘shilib, kerakli admin "
            "huquqlari beriladi.\n\n"
            "2️⃣ Hozircha har 10 sekundda bitta "
            "g‘olib aniqlanadi.\n\n"
            "3️⃣ Har bir muddat tugagach, guruhda "
            "birinchi bo‘lib yozilgan mos xabar egasi "
            "g‘olib hisoblanadi.\n\n"
            "4️⃣ Bot g‘olibning xabariga javob beradi "
            "va uni tabriklaydi.\n\n"
            "5️⃣ Tabrik xabari avtomatik PIN qilinadi.\n\n"
            "6️⃣ Shundan so‘ng yangi 10 sekundlik "
            "bosqich boshlanadi.\n\n"
            "7️⃣ Sovg‘ani guruh egasi yoki sponsori beradi.\n\n"
            "🎁 Sovrin: Ayiqcha 🧸\n\n"
            "❗ Bot to‘g‘ri ishlashi uchun unga guruhda "
            "kerakli admin huquqlarini bering.\n\n"
            "🔥 Guruhingizda faol bo‘ling va Ayiqcha yutib oling!\n\n"
            "SHOVQIN BOT — faollik va sovg‘alar bir joyda!"
        ),
        "settings": "⚙️ Sozlamalar bo‘limi",
        "about_btn": "🎁 Konkurs haqida",
        "settings_btn": "⚙️ Sozlamalar",
        "language_btn": "🌐 Tilni o‘zgartirish",
        "back": "🔙 Orqaga",
        "change_language": "🌐 Tilni o‘zgartirish",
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
            "⏰ Временно один победитель определяется "
            "каждые 10 секунд.\n"
            "Первое подходящее сообщение после окончания "
            "интервала становится победным.\n\n"
            "💬 Вопросы и предложения:\n"
            "@Azizov_11"
        ),
        "settings": "⚙️ Раздел настроек",
        "about_btn": "🎁 О конкурсе",
        "settings_btn": "⚙️ Настройки",
        "language_btn": "🌐 Изменить язык",
        "back": "🔙 Назад",
        "change_language": "🌐 Изменить язык",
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
            "⏰ Temporarily, one winner is selected "
            "every 10 seconds.\n"
            "The first eligible message after the interval wins.\n\n"
            "💬 Questions and suggestions:\n"
            "@Azizov_11"
        ),
        "settings": "⚙️ Settings section",
        "about_btn": "🎁 About giveaway",
        "settings_btn": "⚙️ Settings",
        "language_btn": "🌐 Change language",
        "back": "🔙 Back",
        "change_language": "🌐 Change language",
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
            "⏰ Geçici olarak her 10 saniyede "
            "bir kazanan belirlenir.\n"
            "Süre bittikten sonraki ilk uygun mesajın sahibi kazanır.\n\n"
            "💬 Sorular ve öneriler:\n"
            "@Azizov_11"
        ),
        "settings": "⚙️ Ayarlar bölümü",
        "about_btn": "🎁 Çekiliş hakkında",
        "settings_btn": "⚙️ Ayarlar",
        "language_btn": "🌐 Dili değiştir",
        "back": "🔙 Geri",
        "change_language": "🌐 Dili değiştir",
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


# WINNER MESSAGE

def get_winner_caption(user, lang):
    if user.username:
        name = f"@{user.username}"
    else:
        name = user.full_name

    if lang == "ru":
        return (
            "🎉 Поздравляем! 🎁\n\n"
            f"{name}, вы выиграли Мишку 🧸 "
            "за активность в чате!\n\n"
            "🎯 Шанс на победу: 0.81%\n\n"
            "✅ Подарок действителен.\n\n"
            "💬 Вопросы, предложения и отзывы: @Azizov_11\n\n"
            "‼️ Пишите сообщения в чате, и у вас тоже "
            "появится возможность выиграть Мишку! 🧸\n\n"
            "✅ Здесь могла быть ваша реклама!"
        )

    if lang == "en":
        return (
            "🎉 Congratulations! 🎁\n\n"
            f"{name}, you won a Teddy Bear 🧸 "
            "for being active in the chat!\n\n"
            "🎯 Winning chance: 0.81%\n\n"
            "✅ Gift confirmed.\n\n"
            "💬 Questions, suggestions and feedback: @Azizov_11\n\n"
            "‼️ Send messages in the chat for a chance "
            "to win a Teddy Bear too! 🧸\n\n"
            "✅ Your advertisement could be here!"
        )

    if lang == "tr":
        return (
            "🎉 Tebrikler! 🎁\n\n"
            f"{name}, sohbette aktif olduğunuz için "
            "bir Ayıcık 🧸 kazandınız!\n\n"
            "🎯 Kazanma şansı: 0.81%\n\n"
            "✅ Hediyeniz onaylandı.\n\n"
            "💬 Sorular, öneriler ve görüşler: @Azizov_11\n\n"
            "‼️ Sohbette mesaj yazın ve siz de "
            "Ayıcık kazanma fırsatı yakalayın! 🧸\n\n"
            "✅ Burada reklamınız olabilirdi!"
        )

    return (
        "🎉 Tabriklaymiz! 🎁\n\n"
        f"{name} Siz Ayiqcha 🧸 yutib oldingiz, "
        "chatda faol bo‘lganingiz uchun!\n\n"
        "🎯 Yutib olish imkoniyati: 0.81%\n\n"
        "✅ Sovg‘a amalda.\n\n"
        "💬 Savol, taklif va mulohazalar uchun: @Azizov_11\n\n"
        "‼️ Chatda xabar yozing va siz ham Ayiqcha "
        "yutib olish imkoniyatiga ega bo‘ling! 🧸\n\n"
        "✅ Bu yerda sizning reklamangiz bo‘lishi mumkin edi!"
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

    # Har bir guruh uchun alohida vaqt
    if chat.id not in chats:
        chats[chat.id] = {
            "deadline": now + WAIT_TIME,
        }
        return

    state = chats[chat.id]

    # Muddat hali tugamagan bo‘lsa, kutamiz
    if now < state["deadline"]:
        return

    lang = get_lang(user.id) or "uz"
    caption = get_winner_caption(user, lang)

    try:
        # Rasm bilan tabrik yuborish
        if os.path.isfile(WINNER_IMAGE_PATH):
            with open(WINNER_IMAGE_PATH, "rb") as photo:
                sent = await message.reply_photo(
                    photo=photo,
                    caption=caption
                )
        else:
            print(
                f"Winner image topilmadi: "
                f"{WINNER_IMAGE_PATH}"
            )
            sent = await message.reply_text(caption)

        # Tabrik xabarini PIN qilish
        try:
            await sent.pin()
        except Exception as pin_error:
            print("PIN error:", pin_error)

        # Keyingi 10 sekundlik bosqich
        chats[chat.id] = {
            "deadline": time.monotonic() + WAIT_TIME,
        }

        print(
            f"Winner: {user.id} | "
            f"Chat: {chat.id}"
        )

    except Exception as error:
        print("Winner message error:", error)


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
            pattern=(
                r"^(lang_(uz|ru|en|tr)|"
                r"about|settings|change_language|home)$"
            )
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
    print("WINNER INTERVAL: 10 SECONDS")

    app.run_polling()


if __name__ == "__main__":
    main()
