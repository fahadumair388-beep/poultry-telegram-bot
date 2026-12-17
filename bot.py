
import os
import sqlite3
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

logging.basicConfig(level=logging.INFO)

db = sqlite3.connect("farm.db", check_same_thread=False)
db.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT
)
""")
db.commit()


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👤 My Account", callback_data="account")],
        [InlineKeyboardButton("🐔 Farm Information", callback_data="farm")],
        [InlineKeyboardButton("📞 Contact Admin", callback_data="contact")],
        [InlineKeyboardButton("⚙️ Admin Panel", callback_data="admin")]
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    db.execute(
        "INSERT OR IGNORE INTO users VALUES (?, ?)",
        (user.id, user.first_name)
    )
    db.commit()

    await update.message.reply_text(
        f"Welcome to Al Noor Poultry Farm 🐔\n\n"
        f"Assalam o Alaikum {user.first_name}!\n"
        "Welcome to our Telegram Bot.",
        reply_markup=main_menu()
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "account":
        await query.edit_message_text(
            f"👤 Your Account\n\n"
            f"User ID: {query.from_user.id}\n"
            f"Name: {query.from_user.first_name}",
            reply_markup=main_menu()
        )

    elif query.data == "farm":
        await query.edit_message_text(
            "🐔 Al Noor Poultry Farm\n\n"
            "Welcome to our farm information center.\n"
            "For details about farm services, contact Admin.",
            reply_markup=main_menu()
        )

    elif query.data == "contact":
        await query.edit_message_text(
            "📞 Contact Admin\n\n"
            "Please contact the farm administrator.",
            reply_markup=main_menu()
        )

    elif query.data == "admin":
        if query.from_user.id != ADMIN_ID or ADMIN_ID == 0:
            await query.edit_message_text(
                "⛔ Admin access denied."
            )
            return

        count = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        await query.edit_message_text(
            f"⚙️ ADMIN PANEL\n\n"
            f"Total Users: {count}\n\n"
            f"Commands:\n"
            "/users - Total users\n"
            "/broadcast MESSAGE - Send announcement"
        )


async def users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID or ADMIN_ID == 0:
        return

    count = db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    await update.message.reply_text(
        f"👥 Total Registered Users: {count}"
    )


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID or ADMIN_ID == 0:
        return

    message = " ".join(context.args)

    if not message:
        await update.message.reply_text(
            "Usage: /broadcast Your Message"
        )
        return

    user_list = db.execute(
        "SELECT user_id FROM users"
    ).fetchall()

    sent = 0

    for (user_id,) in user_list:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=message
            )
            sent += 1
        except Exception:
            logging.exception("Could not send message")

    await update.message.reply_text(
        f"Announcement sent to {sent} users."
    )


async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Your Telegram ID: {update.effective_user.id}"
    )


def main():
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN is missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", get_id))
    app.add_handler(CommandHandler("users", users))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CallbackQueryHandler(buttons))

    print("Al Noor Poultry Bot Started!")
    app.run_polling()


if __name__ == "__main__":
    main()
