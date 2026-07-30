from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from features import (
    handle_channel_post,
    handle_audio,
    song_of_the_day,
    shuffle_command,
    latest_song
)
from config import BOT_TOKEN


# --- START COMMAND ---
async def start(update, context):
    await update.message.reply_text(
        "Radio bot online.\n"
        "Send audio in this group to add songs to the library."
    )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("songoftheday", song_of_the_day))
    app.add_handler(CommandHandler("shuffle", shuffle_command))
    app.add_handler(CommandHandler("latest", latest_song))

    # Audio handler 
    app.add_handler(MessageHandler(filters.AUDIO, handle_audio))
    app.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST, handle_channel_post))
    

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
