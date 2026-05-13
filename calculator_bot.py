
import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler
import numexpr

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram Bot Token from environment variables
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context) -> None:
    """Sends a welcome message when the command /start is issued."""
    user = update.effective_user
    await update.message.reply_html(
        f"Hi {user.mention_html()}!\n\n" \
        "Welcome from Calculator Bot!\n\n" \
        "✅ You can now use all calculator commands in DM.\n" \
        "📌 Supported operations:\n" \
        "➕ Addition (+)\n" \
        "➖ Subtraction (-)\n" \
        "✖ Multiplication (*)\n" \
        "➗ Division (/)\n" \
        "🧮 Parentheses ( )\n" \
        "⏫ Exponentiation (^)\n\n" \
        "💡 Example: 2+3*5 or (10+2)^2",
    )

async def calculate(update: Update, context) -> None:
    """Calculates the expression and sends the result with Copy/Delete buttons."""
    expression = update.message.text.replace("^", "**") # Replace ^ with ** for Python's exponentiation
    try:
        # Using numexpr for safe and efficient evaluation
        result = str(numexpr.evaluate(expression))
        
        keyboard = [
            [InlineKeyboardButton("Copy", callback_data=f"copy_{result}"),
             InlineKeyboardButton("Delete", callback_data="delete")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(f"{expression} = {result}", reply_markup=reply_markup)
    except Exception as e:
        await update.message.reply_text(f"Error: Invalid expression or calculation failed. {e}")

async def button(update: Update, context) -> None:
    """Handles button presses (Copy/Delete)."""
    query = update.callback_query
    await query.answer() # Acknowledge the button press

    data = query.data
    if data.startswith("copy_"):
        result_to_copy = data.split("copy_")[1]
        await query.edit_message_text(text=f"Copied: {result_to_copy}")
    elif data == "delete":
        await query.edit_message_text(text="Message deleted.")

def main() -> None:
    """Start the bot."""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set.")
        return

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, calculate))
    application.add_handler(CallbackQueryHandler(button))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
