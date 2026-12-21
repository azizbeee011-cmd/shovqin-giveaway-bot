
import os
import asyncio
import sqlite3
from datetime import datetime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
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
DB = "shovqin.db"

# ---------------- DATABASE ----------------

def db():
    return sqlite3.connect(DB)


def init_db():
    with db() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                lang TEXT DEFAULT 'uz'
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS winners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                username TEXT,
                lang TEXT,
                date TEXT
            )
        """)


def save_user(user_id):
    with db() as con:
        con.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,)
        )


def get_lang(user_id):
    with db() as con:
        row = con.execute(
            "SELECT lang FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()
    return row[0] if row else "uz"


def set_lang(user_id, lang):
    with db() as con:
        con.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        con.execute(
            "UPDATE users SET lang = ? WHERE user_id = ?",
            (lang, user_id)
        )


def user_count():
    with db() as con:
        return con.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


def save_winner(user, lang):
    with db() as con:
        con.execute(
            """INSERT INTO winners (name, username, lang, date)
               VALUES (?, ?, ?, ?)""",
            (
                user.full_name,
                user.username or "",
                lang,
                datetime.now().strftime("%d.%m.%Y %H:%M")
            )
        )


def get_winners():
    with db() as con:
        return con.execute(
            """SELECT name, username, date
               FROM winners ORDER BY id DESC LIMIT 5"""
        ).fetchall()


# ---------------- LANGUAGES ----------------

LANG = {
    "uz": {
        "choose": "🌍 Tilni tanlang:",
        "welcome": "🩵 SHOVQIN GIVEAWAY\n\n"
                   "🎁 Shovqin Giveaway botiga xush kelibsiz!\n"
                   "Faol bo‘ling va ajoyib sovg‘alarni yutib oling!\n\n"
                   "💬 Savol va mulohazalar uchun: @Azizov_11",
        "about": "🎁 KONKURS HAQIDA\n\n"
                 "⏰ Har 4 soatda 1 nafar g‘olib aniqlanadi.\n"
                 "🏆 Har davrda uchinchi xabar egasi g‘olib bo‘ladi.\n\n"
                 "💬 Savol va mulohazalar uchun: @Azizov_11",
        "stats": "📊 BOT STATISTIKASI\n\n👥 Bot foydalanuvchilari: {count} ta",
        "winners": "🏆 OXIRGI G‘OLIBLAR",
        "empty": "Hozircha g‘oliblar yo‘q.",
        "settings": "⚙️ SOZLAMALAR\n\nBu yerda bot tilini o‘zgartirishingiz mumkin.",
        "language": "🌐 Tilni o‘zgartirish",
        "about_btn": "🎁 Konkurs haqida",
        "winners_btn": "🏆 G‘oliblar",
        "stats_btn": "👥 Statistika",
        "settings_btn": "⚙️ Sozlamalar",
        "back": "🔙 Bosh menyu",
        "selected": "✅ Til o‘zbek tiliga o‘zgartirildi!",
        "winner": "🎉 TABRIKLAYMIZ!\n\n"
                  "🎁 Sen @Azizov_11 tomonidan Ayiqcha 🧸 yutib olding!\n\n"
                  "✅ Sovg‘a amalda.\n\n"
                  "🚨 Chatda faol bo‘ling va siz ham sovg‘alar yutib oling!\n\n"
                  "💬 Savol va mulohazalar uchun: @Azizov_11"
    },

    "ru": {
        "choose": "🌍 Выберите язык:",
        "welcome": "🩵 SHOVQIN GIVEAWAY\n\n"
                   "🎁 Добро пожаловать в Shovqin Giveaway!\n"
                   "Будь активным и выигрывай подарки!\n\n"
                   "💬 Вопросы и предложения: @Azizov_11",
        "about": "🎁 О КОНКУРСЕ\n\n"
                 "⏰ Каждые 4 часа определяется 1 победитель.\n"
                 "🏆 Побеждает автор третьего сообщения каждого периода.\n\n"
                 "💬 Вопросы и предложения: @Azizov_11",
        "stats": "📊 СТАТИСТИКА БОТА\n\n👥 Пользователей: {count}",
        "winners": "🏆 ПОСЛЕДНИЕ ПОБЕДИТЕЛИ",
        "empty": "Победителей пока нет.",
        "settings": "⚙️ НАСТРОЙКИ\n\nЗдесь можно изменить язык бота.",
        "language": "🌐 Изменить язык",
        "about_btn": "🎁 О конкурсе",
        "winners_btn": "🏆 Победители",
        "stats_btn": "👥 Статистика",
        "settings_btn": "⚙️ Настройки",
        "back": "🔙 Главное меню",
        "selected": "✅ Язык изменён на русский!",
        "winner": "🎉 ПОЗДРАВЛЯЕМ!\n\n"
                  "🎁 Ты выиграл Мишку 🧸 от @Azizov_11!\n\n"
                  "✅ Подарок подтверждён.\n\n"
                  "🚨 Будь активным в чате и выигрывай подарки!\n\n"
                  "💬 Вопросы и предложения: @Azizov_11"
    },

    "en": {
        "choose": "🌍 Choose your language:",
        "welcome": "🩵 SHOVQIN GIVEAWAY\n\n"
                   "🎁 Welcome to Shovqin Giveaway!\n"
                   "Stay active and win amazing gifts!\n\n"
                   "💬 Questions and suggestions: @Azizov_11",
        "about": "🎁 ABOUT THE GIVEAWAY\n\n"
                 "⏰ One winner is selected every 4 hours.\n"
                 "🏆 The author of the third message wins each round.\n\n"
                 "💬 Questions and suggestions: @Azizov_11",
        "stats": "📊 BOT STATISTICS\n\n👥 Total users: {count}",
        "winners": "🏆 LATEST WINNERS",
        "empty": "There are no winners yet.",
        "settings": "⚙️ SETTINGS\n\nYou can change the bot language here.",
        "language": "🌐 Change language",
        "about_btn": "🎁 About giveaway",
        "winners_btn": "🏆 Winners",
        "stats_btn": "👥 Statistics",
        "settings_btn": "⚙️ Settings",
        "back": "🔙 Main menu",
        "selected": "✅ Language changed to English!",
        "winner": "🎉 CONGRATULATIONS!\n\n"
                  "🎁 You won a Teddy Bear 🧸 from @Azizov_11!\n\n"
                  "✅ Your gift is confirmed.\n\n"
                  "🚨 Stay active in the chat for more chances to win!\n\n"
                  "💬 Questions and suggestions: @Azizov_11"
    },

    "tr": {
        "choose": "🌍 Dilinizi seçin:",
        "welcome": "🩵 SHOVQIN GIVEAWAY\n\n"
                   "🎁 Shovqin Giveaway'e hoş geldiniz!\n"
                   "Aktif olun ve harika hediyeler kazanın!\n\n"
                   "💬 Soru ve öneriler: @Azizov_11",
        "about": "🎁 ÇEKİLİŞ HAKKINDA\n\n"
                 "⏰ Her 4 saatte 1 kazanan belirlenir.\n"
                 "🏆 Her turda üçüncü mesajın sahibi kazanır.\n\n"
                 "💬 Soru ve öneriler: @Azizov_11",
        "stats": "📊 BOT İSTATİSTİKLERİ\n\n👥 Toplam kullanıcı: {count}",
        "winners": "🏆 SON KAZANANLAR",
        "empty": "Henüz kazanan yok.",
        "settings": "⚙️ AYARLAR\n\nBuradan botun dilini değiştirebilirsiniz.",
        "language": "🌐 Dili değiştir",
        "about_btn": "🎁 Çekiliş hakkında",
        "winners_btn": "🏆 Kazananlar",
        "stats_btn": "👥 İstatistikler",
        "settings_btn": "⚙️ Ayarlar",
        "back": "🔙 Ana menü",
        "selected": "✅ Dil Türkçe olarak değiştirildi!",
        "winner": "🎉 TEBRİKLER!\n\n"
                  "🎁 @Azizov_11 tarafından bir Ayıcık 🧸 kazandın!\n\n"
                  "✅ Hediyen onaylandı.\n\n"
                  "🚨 Sohbette aktif ol ve hediye kazanma şansını yakala!\n\n"
                  "💬 Soru ve öneriler: @Azizov_11"
    }
}


# ---------------- MENUS ----------------

def language_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇺🇿 O‘zbekcha", callback_data="lang_uz"),
            InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")
        ],
        [
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
            InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr")
        ]
    ])


def main_keyboard(lang):
    t = LANG[lang]
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(t["about_btn"], callback_data="about"),
            InlineKeyboardButton(t["winners_btn"], callback_data="winners")
        ],
        [
            InlineKeyboardButton(t["stats_btn"], callback_data="stats"),
            InlineKeyboardButton(t["settings_btn"], callback_data="settings")
        ],
        [
            InlineKeyboardButton(t["language"], callback_data="change_language")
        ]
    ])


def back_keyboard(lang):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            LANG[lang]["back"],
            callback_data="home"
        )
    ]])


# ---------------- COMMANDS ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id)

    lang = get_lang(user.id)

    if lang not in LANG:
        lang = "uz"

    await update.effective_message.reply_text(
        LANG[lang]["welcome"] if lang else LANG["uz"]["choose"],
        reply_markup=(
            main_keyboard(lang) if lang else language_keyboard()
        )
    )


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        LANG[get_lang(update.effective_user.id)]["choose"],
        reply_markup=language_keyboard()
    )


# ---------------- BUTTONS ----------------

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user = query.from_user
    save_user(user.id)

    data = query.data

    if data.startswith("lang_"):
        lang = data.replace("lang_", "")
        if lang not in LANG:
            return

        set_lang(user.id, lang)

        await query.edit_message_text(
            LANG[lang]["selected"] + "\n\n" + LANG[lang]["welcome"],
            reply_markup=main_keyboard(lang)
        )
        return

    lang = get_lang(user.id)
    t = LANG[lang]

    if data == "change_language":
        await query.edit_message_text(
            t["choose"],
            reply_markup=language_keyboard()
        )

    elif data == "home":
        await query.edit_message_text(
            t["welcome"],
            reply_markup=main_keyboard(lang)
        )

    elif data == "about":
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
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    t["language"],
                    callback_data="change_language"
                )],
                [InlineKeyboardButton(
                    t["back"],
                    callback_data="home"
                )]
            ])
        )

    elif data == "winners":
        records = get_winners()

        if records:
            lines = []
            for i, (name, username, date) in enumerate(records, 1):
                display = f"@{username}" if username else name
                lines.append(f"{i}. {display} — {date}")
            result = t["winners"] + "\n\n" + "\n".join(lines)
        else:
            result = t["winners"] + "\n\n" + t["empty"]

        await query.edit_message_text(
            result,
            reply_markup=back_keyboard(lang)
        )


# ---------------- GROUP GIVEAWAY ----------------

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

    lang = get_lang(user.id)
    winner_text = LANG[lang]["winner"]

    try:
        await msg.reply_text(winner_text)

        save_winner(user, lang)
        print(f"G'olib: {user.full_name}")

        state["count"] = 0
        state["deadline"] = now + WAIT_TIME

    except Exception as e:
        print(f"Xabar yuborishda xato: {e}")
        state["count"] = 2


# ---------------- START BOT ----------------

async def post_init(app):
    global STARTED_AT

    init_db()
    STARTED_AT = asyncio.get_running_loop().time()
    app.bot_data["chats"] = {}

    print("Shovqin Giveaway 2.0 ishga tushdi!")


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
            buttons,
            pattern="^(lang_|change_language|about$|winners$|stats$|settings$|home$)"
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
