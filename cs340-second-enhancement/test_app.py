import os

os.environ.setdefault("SESSION_SECRET", "test-secret")
os.environ.setdefault("VIEWER_PASSWORD", "viewer-pass")
os.environ.setdefault("COORDINATOR_PASSWORD", "coord-pass")
os.environ.setdefault("ADMIN_PASSWORD", "admin-pass")

from fastapi.testclient import TestClient

from main import app, build_filter, rank_animals, scan_animals


class FakeShelter:
    def __init__(self):
        self.saved_notes = []
        self.created = []

    def read(self, criteria=None, limit=None):
        return [{
            "animal_id": "A100",
            "name": "Luna",
            "breed": "Labrador Retriever Mix",
            "sex_upon_outcome": "Intact Female",
            "age_upon_outcome_in_weeks": 52,
            "outcome_type": "Adoption",
            "location_lat": 30.2,
            "location_long": -97.7,
        }]

    def get_notes(self, animal_id):
        return [note for note in self.saved_notes if note["animal_id"] == animal_id]

    def add_note(self, animal_id, author, text):
        note = {"animal_id": animal_id, "author": author, "text": text, "created_at": "today"}
        self.saved_notes.append(note)
        return note

    def create(self, data):
        self.created.append(data)
        return True


def setup_function():
    app.state.db = FakeShelter()


def login(client, username):
    passwords = {
        "viewer": os.environ["VIEWER_PASSWORD"],
        "coordinator": os.environ["COORDINATOR_PASSWORD"],
        "admin": os.environ["ADMIN_PASSWORD"],
    }
    response = client.post(
        "/login",
        data={"username": username, "password": passwords[username]},
        follow_redirects=False,
    )
    assert response.status_code == 303
    return response


def test_water_filter_keeps_both_age_bounds():
    query = build_filter("Water")
    assert query["sex_upon_outcome"] == "Intact Female"
    assert "Newfoundland" in query["breed"]["$in"]
    assert query["age_upon_outcome_in_weeks"] == {"$gte": 26, "$lte": 156}


def test_other_rescue_filters():
    mountain = build_filter("Mountain")
    disaster = build_filter("Disaster")
    assert mountain["age_upon_outcome_in_weeks"]["$gte"] == 26
    assert mountain["sex_upon_outcome"] == "Intact Male"
    assert "Bloodhound" in disaster["breed"]["$in"]
    assert disaster["age_upon_outcome_in_weeks"]["$lte"] == 300
    assert build_filter("All") == {}


def test_unknown_profile_is_rejected():
    client = TestClient(app)
    login(client, "viewer")
    response = client.get("/animals?profile=Flying")
    assert response.status_code == 400


def test_viewer_cannot_add_a_note():
    client = TestClient(app)
    login(client, "viewer")
    response = client.post("/notes", json={"animal_id": "A100", "text": "Looks ready"})
    assert response.status_code == 403
    assert app.state.db.saved_notes == []


def test_coordinator_can_add_a_note():
    client = TestClient(app)
    login(client, "coordinator")
    response = client.post("/notes", json={"animal_id": "A100", "text": "Good water candidate"})
    assert response.status_code == 200
    assert app.state.db.saved_notes[0]["author"] == "coordinator"


def test_extra_fields_are_rejected():
    client = TestClient(app)
    login(client, "admin")
    response = client.post("/animals", json={
        "animal_id": "A200",
        "animal_type": "Dog",
        "breed": "Newfoundland",
        "sex_upon_outcome": "Intact Female",
        "age_upon_outcome_in_weeks": 40,
        "query": {"$gt": ""},
    })
    assert response.status_code == 422
    assert app.state.db.created == []


def dog(animal_id, breed, sex, weeks):
    return {
        "animal_id": animal_id,
        "breed": breed,
        "sex_upon_outcome": sex,
        "age_upon_outcome_in_weeks": weeks,
    }


def test_water_ranking_skips_other_breeds_and_bad_ages():
    animals = [
        dog("B1", "Beagle", "Intact Female", 91),
        dog("L1", "Labrador Retriever Mix", "Intact Female", 10),
        dog("L2", "Labrador Retriever Mix", "Intact Female", 91),
        dog("L3", "Labrador Retriever Mix", "Intact Female", 30),
    ]
    ranked, _checked = rank_animals(animals, "Water")
    ids = [animal["animal_id"] for animal in ranked]
    assert "B1" not in ids
    assert "L1" not in ids
    assert ids[0] == "L2"


def test_ranking_returns_at_most_ten():
    animals = [
        dog("L%s" % index, "Labrador Retriever Mix", "Intact Female", 40 + index)
        for index in range(12)
    ]
    ranked, _checked = rank_animals(animals, "Water")
    assert len(ranked) == 10


def test_breed_map_checks_fewer_animals_than_the_scan():
    animals = [dog("B%s" % index, "Beagle", "Intact Female", 91) for index in range(200)]
    animals.append(dog("L1", "Labrador Retriever Mix", "Intact Female", 91))
    scanned, scan_checked = scan_animals(animals, "Water")
    ranked, rank_checked = rank_animals(animals, "Water")
    assert scan_checked == 201
    assert rank_checked == 1
    assert rank_checked < scan_checked
    assert scanned[0]["animal_id"] == ranked[0]["animal_id"]
