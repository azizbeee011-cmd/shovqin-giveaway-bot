
import os
import time
import sqlite3
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    PreCheckoutQueryHandler,
    ContextTypes,
    filters,
)

# =========================
# SETTINGS
# =========================

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_PATH = os.getenv("DB_PATH", "shovqin.db")
GIFT_ID = os.getenv("GIFT_ID", "")

GIFT_PRICE = 15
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

# =========================
# DATABASE
# =========================

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                lang TEXT DEFAULT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                charge_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                status TEXT DEFAULT 'pending'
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


# =========================
# TEXTS
# =========================

TEXTS = {
    "uz": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Shovqin Giveaway botiga xush kelibsiz!\n\n"
            "💬 Savol va mulohazalar: @Azizov_11"
        ),
        "choose": "🌐 Tilni tanlang:",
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
        "buy": "🧸 Ayiqcha olish — 15 ⭐",
        "gift_invoice": "🧸 Telegram ayiqchasi",
        "gift_description": "15 Telegram Stars evaziga bitta ayiqcha.",
        "paid": "✅ To‘lov qabul qilindi!",
        "gift_sent": "🎉 Ayiqcha sizga yuborildi! 🧸",
        "gift_error": (
            "⚠️ To‘lov qabul qilindi, lekin sovg‘ani yuborishda "
            "muammo yuz berdi. @Azizov_11 bilan bog‘laning."
        ),
        "no_gift_id": "⚠️ Sovg‘a hali sozlanmagan.",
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
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Добро пожаловать в Shovqin Giveaway!\n\n"
            "💬 Вопросы: @Azizov_11"
        ),
        "choose": "🌐 Выберите язык:",
        "selected": "✅ Язык изменён!",
        "about": (
            "🎁 О КОНКУРСЕ\n\n"
            "⏰ Каждые 4 часа побеждает автор третьего сообщения!\n\n"
            "@Azizov_11"
        ),
        "stats": "👥 Пользователей бота: {count}",
        "settings": "⚙️ Настройки",
        "about_btn": "🎁 О конкурсе",
        "stats_btn": "👥 Статистика",
        "settings_btn": "⚙️ Настройки",
        "language_btn": "🌐 Изменить язык",
        "back": "🔙 Назад",
        "buy": "🧸 Купить мишку — 15 ⭐",
        "gift_invoice": "🧸 Подарок Telegram",
        "gift_description": "Один мишка за 15 Telegram Stars.",
        "paid": "✅ Оплата принята!",
        "gift_sent": "🎉 Мишка отправлен вам! 🧸",
        "gift_error": "⚠️ Оплата принята, но возникла проблема с подарком. Свяжитесь с @Azizov_11.",
        "no_gift_id": "⚠️ Подарок пока не настроен.",
        "winner": (
            "🎉 Поздравляем! 🎁\n"
            "Вы выиграли Мишку 🧸 от @Azizov_11!\n\n"
            "✅ Подарок действителен.\n"
            "💬 Вопросы: @Azizov_11"
        ),
    },

    "en": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Welcome to Shovqin Giveaway!\n\n"
            "💬 Questions: @Azizov_11"
        ),
        "choose": "🌐 Choose your language:",
        "selected": "✅ Language changed!",
        "about": (
            "🎁 ABOUT THE GIVEAWAY\n\n"
            "⏰ Every 4 hours, the author of the third message wins!\n\n"
            "@Azizov_11"
        ),
        "stats": "👥 Total bot users: {count}",
        "settings": "⚙️ Settings",
        "about_btn": "🎁 About giveaway",
        "stats_btn": "👥 Statistics",
        "settings_btn": "⚙️ Settings",
        "language_btn": "🌐 Change language",
        "back": "🔙 Back",
        "buy": "🧸 Get a bear — 15 ⭐",
        "gift_invoice": "🧸 Telegram gift",
        "gift_description": "One teddy bear for 15 Telegram Stars.",
        "paid": "✅ Payment received!",
        "gift_sent": "🎉 Your teddy bear has been sent! 🧸",
        "gift_error": "⚠️ Payment received, but gift delivery failed. Contact @Azizov_11.",
        "no_gift_id": "⚠️ Gift is not configured yet.",
        "winner": "🎉 Congratulations! You won a Teddy Bear from @Azizov_11! 🧸",
    },

    "tr": {
        "welcome": (
            "💙 SHOVQIN GIVEAWAY\n\n"
            "🎁 Shovqin Giveaway botuna hoş geldiniz!\n\n"
            "💬 Sorular: @Azizov_11"
        ),
        "choose": "🌐 Lütfen dilinizi seçin:",
        "selected": "✅ Dil değiştirildi!",
        "about": (
            "🎁 ÇEKİLİŞ HAKKINDA\n\n"
            "⏰ Her 4 saatte bir üçüncü mesajın sahibi kazanır!\n\n"
            "@Azizov_11"
        ),
        "stats": "👥 Bot kullanıcıları: {count}",
        "settings": "⚙️ Ayarlar",
        "about_btn": "🎁 Çekiliş hakkında",
        "stats_btn": "👥 İstatistikler",
        "settings_btn": "⚙️ Ayarlar",
        "language_btn": "🌐 Dili değiştir",
        "back": "🔙 Geri",
        "buy": "🧸 Ayıcık al — 15 ⭐",
        "gift_invoice": "🧸 Telegram hediyesi",
        "gift_description": "15 Telegram Stars karşılığında bir ayıcık.",
        "paid": "✅ Ödeme alındı!",
        "gift_sent": "🎉 Ayıcığınız gönderildi! 🧸",
        "gift_error": "⚠️ Ödeme alındı ancak hediye gönderilemedi. @Azizov_11 ile iletişime geçin.",
        "no_gift_id": "⚠️ Hediye henüz ayarlanmadı.",
        "winner": "🎉 Tebrikler! @Azizov_11 tarafından bir Ayıcık kazandınız! 🧸",
    },
}


# =========================
# KEYBOARDS
# =========================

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
            InlineKeyboardButton(t["buy"], callback_data="buy_gift"),
        ],
        [
            InlineKeyboardButton(t["settings_btn"], callback_data="settings"),
        ],
        [
            InlineKeyboardButton(t["language_btn"], callback_data="change_language"),
        ],
    ])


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


def back_keyboard(lang):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            TEXTS[lang]["back"],
            callback_data="home"
        )
    ]])


# =========================
# START
# =========================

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


# =========================
# GIFT PURCHASE
# =========================

async def buy_gift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    lang = get_lang(user_id) or "uz"
    t = TEXTS[lang]

    if not GIFT_ID:
        await query.message.reply_text(t["no_gift_id"])
        return

    await context.bot.send_invoice(
        chat_id=user_id,
        title=t["gift_invoice"],
        description=t["gift_description"],
        payload="shovqin_bear_15",
        provider_token="",
        currency="XTR",
        prices=[
            LabeledPrice("Telegram ayiqchasi", GIFT_PRICE)
        ],
    )


async def precheckout(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.pre_checkout_query

    if (
        query.invoice_payload != "shovqin_bear_15"
        or query.currency != "XTR"
        or query.total_amount != GIFT_PRICE
    ):
        await query.answer(
            ok=False,
            error_message="To‘lov ma'lumotlari noto‘g‘ri."
        )
        return

    await query.answer(ok=True)


async def successful_payment(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    payment = update.message.successful_payment
    user_id = update.effective_user.id
    lang = get_lang(user_id) or "uz"
    t = TEXTS[lang]

    if payment.invoice_payload != "shovqin_bear_15":
        return

    if (
        payment.currency != "XTR"
        or payment.total_amount != GIFT_PRICE
    ):
        await update.message.reply_text(
            "⚠️ To‘lov summasi tekshiruvdan o‘tmadi."
        )
        return

    charge_id = payment.telegram_payment_charge_id

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO payments
            (charge_id, user_id, status)
            VALUES (?, ?, 'pending')
            """,
            (charge_id, user_id)
        )
        conn.commit()

        if cursor.rowcount == 0:
            return

    try:
        await context.bot.send_gift(
            user_id=user_id,
            gift_id=GIFT_ID
        )

        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "UPDATE payments SET status='delivered' WHERE charge_id=?",
                (charge_id,)
            )
            conn.commit()

        await update.message.reply_text(t["gift_sent"])

    except Exception:
        logger.exception("Gift delivery failed for user %s", user_id)

        await update.message.reply_text(t["gift_error"])


# =========================
# GIFT CHECK
# =========================

async def giftcheck(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    try:
        gifts = await context.bot.get_available_gifts()

        if not gifts.gifts:
            await update.message.reply_text(
                "Hozircha sovg‘alar mavjud emas."
            )
            return

        text = "🎁 MAVJUD SOVG‘ALAR:\n\n"

        for gift in gifts.gifts:
            text += (
                f"🆔 ID: {gift.id}\n"
                f"⭐ Narxi: {gift.star_count}\n\n"
            )

        await update.message.reply_text(text)

    except Exception:
        logger.exception("Gift check failed")
        await update.message.reply_text(
            "❌ Sovg‘alarni tekshirishda xatolik."
        )


# =========================
# CALLBACKS
# =========================

async def callbacks(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data

    save_user(user_id)

    if data == "buy_gift":
        await buy_gift(update, context)
        return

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


# =========================
# GIVEAWAY SYSTEM
# =========================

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


# =========================
# MAIN
# =========================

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
            pattern=r"^(lang_(uz|ru|en|tr)|about|stats|settings|change_language|home|buy_gift)$"
        )
    )

    app.add_handler(PreCheckoutQueryHandler(precheckout))

    app.add_handler(
        MessageHandler(
            filters.SUCCESSFUL_PAYMENT,
            successful_payment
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
