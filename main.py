import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

logging.basicConfig(level=logging.INFO)

# Per-user auto-reply cooldown
cooldowns = {}

WELCOME = (
    "Welcome! I'm the automation assistant for my master.\n\n"
    "I help visitors when my master is unavailable."
)

ABOUT = (
    "🤖 Offline Assistant\n\n"
    "Features:\n"
    "• Offline auto-replies\n"
    "• 10-minute message cooldown\n"
    "• Private message notifications\n"
    "• Separate reporting options"
)

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("About This Bot", callback_data="about")],
        [InlineKeyboardButton("How It Works", callback_data="help")],
        [InlineKeyboardButton("Report Master", callback_data="report_master")],
        [InlineKeyboardButton("Report Bot", callback_data="report_bot")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME, reply_markup=menu())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send a message to this bot to receive an offline response.\n"
        "The automatic reply has a 10-minute cooldown per user.",
        reply_markup=menu()
    )

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ABOUT, reply_markup=menu())

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "about":
        await query.message.reply_text(ABOUT)

    elif query.data == "help":
        await query.message.reply_text(
            "Send a message here. Your message will be forwarded privately "
            "to the bot owner."
        )

    elif query.data in ("report_master", "report_bot"):
        context.user_data["report_type"] = query.data
        await query.message.reply_text(
            "Please send your report in your next message."
        )

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message
    if not user or not message:
        return

    report_type = context.user_data.pop("report_type", None)

    if OWNER_ID:
        if report_type:
            await context.bot.send_message(
                OWNER_ID,
                f"📩 New {report_type.replace('_', ' ').title()} report\n"
                f"From: {user.full_name}\n"
                f"Username: @{user.username or 'none'}\n"
                f"User ID: {user.id}\n"
                f"Report: {message.text or '[non-text message]'}"
            )
        else:
            await context.bot.send_message(
                OWNER_ID,
                f"📨 New message\n"
                f"From: {user.full_name}\n"
                f"Username: @{user.username or 'none'}\n"
                f"User ID: {user.id}\n"
                f"Message: {message.text or '[non-text message]'}"
            )

    if report_type:
        await message.reply_text("Your report has been submitted.")
        return

    now = message.date.timestamp()
    last = cooldowns.get(user.id, 0)

    if now - last >= 600:
        await message.reply_text(
            "My master is currently offline. You can wait and message later. Stay tuned!"
        )
        cooldowns[user.id] = now

async def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, messages))

    print("Offline Assistant is running.")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await __import__("asyncio").Event().wait()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
