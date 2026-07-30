from pymongo import MongoClient
from datetime import datetime
from config import MONGO_URI, DB_NAME

class DB:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[DB_NAME]

        self.songs = self.db["songs"]
        self.history = self.db["song_of_day_history"]
        self.shuffle = self.db["shuffle_queue"]

    # --- SONG STORAGE ---
    def add_song(self, song_uid, file_id, chat_id, message_id, title, performer, duration):
        self.songs.insert_one({
            "song_uid": song_uid,
            "file_id": file_id,
            "chat_id": chat_id,
            "message_id": message_id,
            "title": title,
            "performer": performer,
            "duration": duration,
            "count": 1,
            "added_at": datetime.utcnow()
        })

    def increment_song_count(self, song_uid):
        self.songs.update_one(
            {"song_uid": song_uid},
            {"$inc": {"count": 1}}
        )

    def get_song(self, song_uid):
        return self.songs.find_one({"song_uid": song_uid})

    def get_all_songs(self):
        return list(self.songs.find())

    # --- SONG OF THE DAY ---
    def get_recent_song_of_day(self, limit=3):
        return list(self.history.find().sort("date", -1).limit(limit))

    def save_song_of_day(self, song_uid):
        self.history.insert_one({
            "date": datetime.utcnow().strftime("%Y-%m-%d"),
            "song_uid": song_uid
        })

    # --- SHUFFLE QUEUE ---
    def get_shuffle_queue(self):
        return self.shuffle.find_one({"_id": "global"})

    def save_shuffle_queue(self, queue):
        self.shuffle.update_one(
            {"_id": "global"},
            {"$set": {"queue": queue, "position": 0}},
            upsert=True
        )

    def advance_shuffle_position(self):
        self.shuffle.update_one(
            {"_id": "global"},
            {"$inc": {"position": 1}}
        )
