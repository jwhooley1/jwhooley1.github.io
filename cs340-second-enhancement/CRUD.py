import os
from datetime import datetime, timezone

from pymongo import MongoClient


class AnimalShelter(object):
    """CRUD for the animals collection, plus decision notes."""

    def __init__(self, user_name=None, password=None):
        # Username and password use the old Apporto host. Otherwise use MONGODB_URI.
        if user_name and password:
            uri = (
                f"mongodb://{user_name}:{password}"
                "@nv-desktop-services.apporto.com:31962/"
                "?directConnection=true&appName=mongosh+1.8.0"
            )
        else:
            uri = os.environ.get("MONGODB_URI")
            if not uri:
                raise Exception("Set MONGODB_URI, or pass a username and password")

        self.client = MongoClient(uri)
        self.database = self.client["AAC"]
        self.collection = self.database["animals"]
        self.notes = self.database["notes"]

    def create(self, data):
        if data is None:
            raise Exception("Nothing to save because data parameter is empty")
        self.collection.insert_one(data)
        return True

    def read(self, criteria=None, limit=None):
        if criteria is None:
            criteria = {}
        cursor = self.collection.find(criteria, {"_id": False})
        if limit:
            cursor = cursor.limit(int(limit))
        # Return a list so the page and the JSON route can both loop over it.
        return list(cursor)

    def update(self, query, data):
        if data is None:
            raise Exception("Could not update document")
        return self.collection.update_one(query, data)

    def delete(self, data):
        if data is None:
            raise Exception("Could not delete document")
        return self.collection.delete_one(data)

    def get_notes(self, animal_id):
        cursor = self.notes.find(
            {"animal_id": animal_id},
            {"_id": False},
        ).sort("created_at", 1)
        return list(cursor)

    def add_note(self, animal_id, author, text):
        note = {
            "animal_id": animal_id,
            "author": author,
            "text": text,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        }
        self.notes.insert_one(note)
        note.pop("_id", None)
        return note
