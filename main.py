import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes
import yt_dlp

BOT_TOKEN = "8667794479:AAEl8boIsXdYz6Ubxuayk7oUdVE07PASYvM"
ADMIN_ID = 1292053214

users = set()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    users.add(user_id)
    await update.message.reply_text("Welcome! Send me a link to download 🎬")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    msg = " ".join(context.args)
    count = 0

    for user in users:
        try:
            await context.bot.send_message(chat_id=user, text=msg)
            count += 1
        except:
            pass

    await update.message.reply_text(f"Broadcast sent to {count} users")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    users.add(user_id)

    url = update.message.text
    await update.message.reply_text("Downloading...")

    ydl_opts = {
        'outtmpl': 'video.%(ext)s'
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        for file in os.listdir():
            if file.endswith(".mp4") or file.endswith(".mkv") or file.endswith(".webm"):
                await update.message.reply_video(video=open(file, 'rb'))
                os.remove(file)
                break

    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

print("Bot running...")
app.run_polling()
