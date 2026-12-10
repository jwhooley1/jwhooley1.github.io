"""Load animals.csv into AAC.animals. Running it again replaces the same ids."""

import csv
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(".env")
load_dotenv("atlas-credentials.env")

# A few starter notes so the notes panel is not empty on the first click.
STARTER_NOTES = [
    ("A900101", "coordinator", "Lucy fits the water profile. Calm around the boat."),
    ("A900201", "coordinator", "Rex is a strong mountain candidate. Check recall next week."),
    ("A900301", "admin", "Duke is on the disaster list. Needs a second handler visit."),
    ("A900303", "coordinator", "Tracker is older but still in the disaster age window."),
]


def number(value):
    if value == "":
        return None
    if "." in value:
        return float(value)
    return int(value)


def load_rows(path):
    documents = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            documents.append({
                "rec_num": number(row["rec_num"]),
                "age_upon_outcome": row["age_upon_outcome"],
                "animal_id": row["animal_id"],
                "animal_type": row["animal_type"],
                "name": row["name"],
                "breed": row["breed"],
                "color": row["color"],
                "date_of_birth": row["date_of_birth"],
                "datetime": row["datetime"],
                "monthyear": row["monthyear"],
                "outcome_subtype": row["outcome_subtype"],
                "outcome_type": row["outcome_type"],
                "sex_upon_outcome": row["sex_upon_outcome"],
                "location_lat": number(row["location_lat"]),
                "location_long": number(row["location_long"]),
                "age_upon_outcome_in_weeks": number(row["age_upon_outcome_in_weeks"]),
            })
    return documents


def main():
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        raise SystemExit("Set MONGODB_URI before running seed.py")

    client = MongoClient(uri, serverSelectionTimeoutMS=8000)
    database = client["AAC"]
    animals = database["animals"]
    notes = database["notes"]

    documents = load_rows("animals.csv")
    animal_ids = [doc["animal_id"] for doc in documents]

    animals.delete_many({"animal_id": {"$in": animal_ids}})
    animals.insert_many(documents)

    notes.delete_many({"animal_id": {"$in": [item[0] for item in STARTER_NOTES]}})
    notes.insert_many([
        {"animal_id": animal_id, "author": author, "text": text, "created_at": "2018-08-01 09:00 UTC"}
        for animal_id, author, text in STARTER_NOTES
    ])

    print(f"Seeded {len(documents)} animals into AAC.animals")
    print(f"Seeded {len(STARTER_NOTES)} notes into AAC.notes")
    print(f"AAC.animals now has {animals.count_documents({})} documents")
    client.close()


if __name__ == "__main__":
    main()
