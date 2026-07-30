import random
from datetime import datetime
from db import DB

db = DB()

# Only accept audio + commands from this group
GROUP_ID = -1004460968833


# --- AUDIO HANDLING ---
async def handle_audio(update, context):
    if update.effective_chat.id != GROUP_ID:
        return
    
    msg = update.message or update.channel_post
    
    if not msg:
        print("DEBUG: No message object")
        return

    audio = msg.audio or msg.voice or msg.document or msg.video

    song_uid = audio.file_unique_id
    msg_id = update.message.message_id

    if audio.duration == 30:
        return

    existing = db.get_song(song_uid)

    if existing:
        db.increment_song_count(song_uid)
    else:
        db.add_song(
            song_uid=song_uid,
            file_id=audio.file_id,
            chat_id=GROUP_ID,
            message_id=msg_id,
            title=audio.title,
            performer=audio.performer,
            duration=audio.duration,
        )


async def handle_channel_post(update, context):
    msg = update.channel_post
        

# --- SONG OF THE DAY ---
async def song_of_the_day(update, context):
    today = datetime.now().strftime("%Y-%m-%d")

    # Check if today's SOTD already exists
    todays_entry = db.history.find_one({"date": today})

    if todays_entry:
        # Already chosen today — return the same song
        song = db.songs.find_one({"song_uid": todays_entry["song_uid"]})
        await update.message.reply_audio(song["file_id"])
        return

    # Otherwise pick a new one
    all_songs = list(db.songs.find())

    # Get last 3 days
    history = list(db.history.find().sort("date", -1).limit(3))
    recent_uids = [h["song_uid"] for h in history]

    # Filter out recent songs
    candidates = [s for s in all_songs if s["song_uid"] not in recent_uids]

    if not candidates:
        candidates = all_songs

    import random
    chosen = random.choice(candidates)

    # Save today's pick
    db.history.insert_one({
        "date": today,
        "song_uid": chosen["song_uid"]
    })

    # Trim history to last 3 entries
    if db.history.count_documents({}) > 3:
        oldest = db.history.find().sort("date", 1).limit(1)
        db.history.delete_one({"_id": oldest[0]["_id"]})

    await update.message.reply_audio(chosen["file_id"])


# async def song_of_the_day(update, context):
#     if update.effective_chat.id != GROUP_ID:
#         return

#     songs = db.get_all_songs()
#     if not songs:
#         await update.message.reply_text("No songs stored yet.")
#         return

#     recent = db.get_recent_song_of_day(5)
#     recent_uids = [r["song_uid"] for r in recent]

#     candidates = [s for s in songs if s["song_uid"] not in recent_uids]
#     if not candidates:
#         candidates = songs

#     chosen = random.choice(candidates)
#     db.save_song_of_day(chosen["song_uid"])

#     await context.bot.send_audio(
#         chat_id=GROUP_ID,
#         audio=chosen["file_id"],
#         caption=(
#             f"🎵 Song of the Day\n"
#             f"{chosen.get('title', 'Unknown')} – {chosen.get('performer', 'Unknown')}\n"
#             f"Sent {chosen.get('count', 1)} times"
#         )
#     )


# --- SHUFFLE ---
def get_next_shuffle_uid():
    q = db.get_shuffle_queue()

    if not q or q["position"] >= len(q["queue"]):
        songs = db.get_all_songs()
        if not songs:
            return None

        queue = [s["song_uid"] for s in songs]
        random.shuffle(queue)

        db.save_shuffle_queue(queue)
        q = db.get_shuffle_queue()

    uid = q["queue"][q["position"]]
    db.advance_shuffle_position()
    return uid


async def shuffle_command(update, context):
    if update.effective_chat.id != GROUP_ID:
        return

    uid = get_next_shuffle_uid()
    if not uid:
        await update.message.reply_text("No songs available to shuffle.")
        return

    song = db.get_song(uid)

    await context.bot.send_audio(
        chat_id=GROUP_ID,
        audio=song["file_id"],
        caption=(
            f"🔀 Shuffled\n"
            f"{song.get('title', 'Unknown')} – {song.get('performer', 'Unknown')}\n"
            f"Sent {song.get('count', 1)} times"
        )
    )


# --- LATEST SONG ---
async def latest_song(update, context):
    if update.effective_chat.id != GROUP_ID:
        return

    songs = db.get_all_songs()
    if not songs:
        await update.message.reply_text("No songs stored yet.")
        return

    latest = sorted(
        songs,
        key=lambda s: s.get("added_at", datetime.min),
        reverse=True
    )[0]

    await context.bot.send_audio(
        chat_id=GROUP_ID,
        audio=latest["file_id"],
        caption=(
            f"🆕 Latest Song Added\n"
            f"{latest.get('title', 'Unknown')} – {latest.get('performer', 'Unknown')}\n"
            f"Sent {latest.get('count', 1)} times"
        )
    )
