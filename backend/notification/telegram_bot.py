import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Global state for kill switch (for demo, should be persistent in production)
KILL_SWITCH = {"active": False, "paused": False}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("AI Trading Bot aktif. Gunakan /recommend untuk simulasi notifikasi trading.")

async def recommend(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if KILL_SWITCH["active"]:
        await update.message.reply_text("⚠️ Bot dalam mode STOP. Tidak ada eksekusi otomatis.")
        return
    if KILL_SWITCH["paused"]:
        await update.message.reply_text("⏸️ Bot dalam mode PAUSE. Tidak ada eksekusi otomatis.")
        return
    # Contoh pesan rekomendasi
    symbol = "AAPL"
    action = "BUY"
    reasoning = "RSI oversold, MACD bullish crossover"
    confidence = 0.87
    msg = (
        f"Rekomendasi AI:\n"
        f"Symbol: {symbol}\n"
        f"Action: {action}\n"
        f"Reasoning: {reasoning}\n"
        f"Confidence: {confidence:.2f}\n"
    )
    keyboard = [
        [InlineKeyboardButton("Approve", callback_data="approve"),
         InlineKeyboardButton("Reject", callback_data="reject")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(msg, reply_markup=reply_markup)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "approve":
        await query.edit_message_text(text="Trade approved ✅")
    elif query.data == "reject":
        await query.edit_message_text(text="Trade rejected ❌")

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    KILL_SWITCH["active"] = True
    await update.message.reply_text("🚨 Bot telah di-STOP. Semua eksekusi otomatis dihentikan.")

async def pause(update: Update, context: ContextTypes.DEFAULT_TYPE):
    KILL_SWITCH["paused"] = True
    await update.message.reply_text("⏸️ Bot dalam mode PAUSE. Tidak ada eksekusi otomatis.")

async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    KILL_SWITCH["active"] = False
    KILL_SWITCH["paused"] = False
    await update.message.reply_text("▶️ Bot telah di-RESUME. Eksekusi otomatis aktif kembali.")

def main():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("recommend", recommend))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("pause", pause))
    app.add_handler(CommandHandler("resume", resume))
    app.add_handler(CallbackQueryHandler(button))
    print("Telegram bot running. Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()