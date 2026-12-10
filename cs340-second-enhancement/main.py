import hashlib
import heapq
import html
import os
import re

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from CRUD import AnimalShelter

# Load local secrets. Real values stay in .env and atlas-credentials.env.
load_dotenv(".env")
load_dotenv("atlas-credentials.env")

app = FastAPI(title="Grazioso Salvare")
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("SESSION_SECRET", "local-dev-secret"),
    same_site="lax",
    https_only=False,
)

# The browser sends one of these names. It never sends a Mongo query.
FILTERS = {
    "Water": {
        "summary": "Intact female dogs, 26 to 156 weeks. Labrador Retriever Mix, Chesapeake Bay Retriever, Newfoundland.",
        "query": {
            "animal_type": "Dog",
            "breed": {"$in": [
                "Labrador Retriever Mix",
                "Chesapeake Bay Retriever",
                "Newfoundland",
            ]},
            "sex_upon_outcome": "Intact Female",
            # Both bounds have to be in this one field. Two separate keys
            # would keep only the second one.
            "age_upon_outcome_in_weeks": {"$gte": 26, "$lte": 156},
        },
    },
    "Mountain": {
        "summary": "Intact male dogs, 26 to 156 weeks. German Shepherd, Alaskan Malamute, Old English Sheepdog, Siberian Husky, Rottweiler.",
        "query": {
            "animal_type": "Dog",
            "breed": {"$in": [
                "German Shepherd",
                "Alaskan Malamute",
                "Old English Sheepdog",
                "Siberian Husky",
                "Rottweiler",
            ]},
            "sex_upon_outcome": "Intact Male",
            "age_upon_outcome_in_weeks": {"$gte": 26, "$lte": 156},
        },
    },
    "Disaster": {
        "summary": "Intact male dogs, 20 to 300 weeks. Doberman Pinscher, German Shepherd, Golden Retriever, Bloodhound, Rottweiler.",
        "query": {
            "animal_type": "Dog",
            "breed": {"$in": [
                "Doberman Pinscher",
                "German Shepherd",
                "Golden Retriever",
                "Bloodhound",
                "Rottweiler",
            ]},
            "sex_upon_outcome": "Intact Male",
            "age_upon_outcome_in_weeks": {"$gte": 20, "$lte": 300},
        },
    },
    "All": {
        "summary": "Every animal record. No rescue rule is applied.",
        "query": {},
    },
}

ANIMAL_FIELDS = {
    "animal_id",
    "name",
    "animal_type",
    "breed",
    "sex_upon_outcome",
    "age_upon_outcome_in_weeks",
    "outcome_type",
    "location_lat",
    "location_long",
    "color",
}

PAGE_LIMIT = 100
TOP_K = 10


def build_filter(profile):
    if profile not in FILTERS:
        raise ValueError("Unknown profile")
    return FILTERS[profile]["query"]


def profile_rule(profile):
    query = build_filter(profile)
    if not query:
        return None
    age = query["age_upon_outcome_in_weeks"]
    return {
        "breeds": query["breed"]["$in"],
        "sex": query["sex_upon_outcome"],
        "min_weeks": age["$gte"],
        "max_weeks": age["$lte"],
    }


def animal_age(animal):
    try:
        return float(animal.get("age_upon_outcome_in_weeks"))
    except (TypeError, ValueError):
        return None


def matches_rule(animal, rule):
    age = animal_age(animal)
    if age is None:
        return False
    return (
        animal.get("sex_upon_outcome") == rule["sex"]
        and rule["min_weeks"] <= age <= rule["max_weeks"]
    )


def fitness_score(age, rule):
    # 1.0 at the middle of the age window, lower toward either edge.
    middle = (rule["min_weeks"] + rule["max_weeks"]) / 2
    half = (rule["max_weeks"] - rule["min_weeks"]) / 2
    if half == 0:
        return 1.0
    return 1 - (abs(age - middle) / half)


def top_matches(matches, rule):
    # Min-heap of size TOP_K. The lowest score is the first one popped.
    heap = []
    for animal in matches:
        score = fitness_score(animal_age(animal), rule)
        heapq.heappush(heap, (score, animal.get("animal_id") or "", animal))
        if len(heap) > TOP_K:
            heapq.heappop(heap)
    ranked = []
    for score, _animal_id, animal in sorted(heap, reverse=True):
        row = dict(animal)
        row["score"] = round(score, 2)
        ranked.append(row)
    return ranked


def scan_animals(animals, profile):
    """Old path. Every animal is checked against the profile."""
    rule = profile_rule(profile)
    checked = 0
    matches = []
    for animal in animals:
        checked += 1
        if matches_rule(animal, rule):
            matches.append(animal)
    return top_matches(matches, rule), checked


def rank_animals(animals, profile):
    """Breed map, then a heap of the 10 closest ages.

    The old scan checks every animal, which is O(N). Building this map is
    one O(N) pass. A search then looks only at the chosen breeds. If that
    count is n and the shortlist length is k, the heap work is O(n log k).
    The extra memory is one list per breed.
    """
    rule = profile_rule(profile)
    breed_map = {}
    for animal in animals:
        breed_map.setdefault(animal.get("breed"), []).append(animal)

    checked = 0
    matches = []
    for breed in rule["breeds"]:
        for animal in breed_map.get(breed, []):
            checked += 1
            if matches_rule(animal, rule):
                matches.append(animal)
    return top_matches(matches, rule), checked


def animals_for(db, profile):
    if profile == "All":
        return db.read({}, limit=PAGE_LIMIT)
    dogs = db.read({"animal_type": "Dog"})
    ranked, _checked = rank_animals(dogs, profile)
    return ranked


def users():
    # Passwords come from the environment. They are not written in this file.
    return {
        "viewer": {"role": "viewer", "password": os.environ.get("VIEWER_PASSWORD", "")},
        "coordinator": {"role": "coordinator", "password": os.environ.get("COORDINATOR_PASSWORD", "")},
        "admin": {"role": "admin", "password": os.environ.get("ADMIN_PASSWORD", "")},
    }


def password_matches(typed_password, real_password):
    if not real_password:
        return False
    typed = hashlib.sha256(typed_password.encode("utf-8")).hexdigest()
    real = hashlib.sha256(real_password.encode("utf-8")).hexdigest()
    return typed == real


def current_user(request: Request):
    username = request.session.get("username")
    role = request.session.get("role")
    if not username or not role:
        return None
    return {"username": username, "role": role}


def get_db(request: Request):
    db = getattr(request.app.state, "db", None)
    if db is None:
        db = AnimalShelter()
        request.app.state.db = db
    return db


def require_login(request: Request):
    user = current_user(request)
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in required")
    return user


def require_admin(request: Request):
    user = require_login(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Your role cannot do that")
    return user


def esc(value):
    if value is None:
        return ""
    return html.escape(str(value))


def render_login(bad_login=False):
    message = "<p class='error'>Those credentials were not recognized.</p>" if bad_login else ""
    return f"""
    <html>
    <head><title>Sign in</title><style>{STYLE}</style></head>
    <body>
      <h1>Grazioso Salvare</h1>
      <p>Sign in to look at rescue candidates.</p>
      {message}
      <form method="post" action="/login">
        <label>Username<br><input name="username" required></label><br><br>
        <label>Password<br><input name="password" type="password" required></label><br><br>
        <button type="submit">Sign in</button>
      </form>
    </body>
    </html>
    """


def render_page(user, profile, animals, notes, db_error):
    radios = []
    for name in FILTERS:
        checked = "checked" if name == profile else ""
        radios.append(
            f"<label><input type='radio' name='profile' value='{name}' {checked}> {name}</label>"
        )

    if db_error:
        table = "<p class='error'>Could not reach the animal database.</p>"
    elif not animals:
        table = "<p>No animals match this profile.</p>"
    else:
        rows = []
        show_score = profile != "All"
        for animal in animals:
            animal_id = animal.get("animal_id", "")
            link = f"/?profile={esc(profile)}&animal_id={esc(animal_id)}"
            score_cell = f"<td>{esc(animal.get('score'))}</td>" if show_score else ""
            rows.append(
                "<tr>"
                f"<td><a href='{link}'>{esc(animal_id)}</a></td>"
                f"<td>{esc(animal.get('name') or 'Unnamed')}</td>"
                f"<td>{esc(animal.get('breed'))}</td>"
                f"<td>{esc(animal.get('sex_upon_outcome'))}</td>"
                f"<td>{esc(animal.get('age_upon_outcome_in_weeks'))}</td>"
                f"<td>{esc(animal.get('outcome_type'))}</td>"
                f"<td>{esc(animal.get('location_lat'))}</td>"
                f"<td>{esc(animal.get('location_long'))}</td>"
                f"{score_cell}"
                "</tr>"
            )
        score_heading = "<th>Score</th>" if show_score else ""
        caption = (
            "Showing the 10 closest age matches."
            if show_score
            else "Showing up to %s matches." % PAGE_LIMIT
        )
        table = """
        <table>
          <tr>
            <th>Id</th><th>Name</th><th>Breed</th><th>Sex</th>
            <th>Weeks</th><th>Outcome</th><th>Lat</th><th>Long</th>
            %s
          </tr>
          %s
        </table>
        <p>%s</p>
        """ % (score_heading, "".join(rows), caption)

    selected = ""
    animal_id = notes["animal_id"] if notes else ""
    if animal_id:
        note_rows = "".join(
            f"<li><strong>{esc(note.get('author'))}</strong> "
            f"({esc(note.get('created_at'))}): {esc(note.get('text'))}</li>"
            for note in notes["items"]
        ) or "<li>No notes yet.</li>"
        form = ""
        if user["role"] in ("coordinator", "admin"):
            form = f"""
            <form method="post" action="/notes">
              <input type="hidden" name="profile" value="{esc(profile)}">
              <input type="hidden" name="animal_id" value="{esc(animal_id)}">
              <label>Add a note<br>
                <textarea name="text" maxlength="500" required></textarea>
              </label><br>
              <button type="submit">Save note</button>
            </form>
            """
        else:
            form = "<p>Viewers can read notes. Coordinators and admins can add them.</p>"
        selected = f"""
        <h2>Notes for {esc(animal_id)}</h2>
        <ul>{note_rows}</ul>
        {form}
        """

    return f"""
    <html>
    <head><title>Grazioso Salvare</title><style>{STYLE}</style></head>
    <body>
      <div class="top">
        <h1>Grazioso Salvare</h1>
        <form method="post" action="/logout">
          <span>{esc(user['username'])} ({esc(user['role'])})</span>
          <button type="submit">Log out</button>
        </form>
      </div>
      <img src="/logo.png" alt="Grazioso Salvare logo" height="80">
      <form method="get" action="/">
        {''.join(radios)}
        <button type="submit">Show</button>
      </form>
      <p>{esc(FILTERS[profile]['summary'])}</p>
      {table}
      {selected}
    </body>
    </html>
    """


STYLE = """
body { font-family: Arial, sans-serif; margin: 24px; color: #222; }
table { border-collapse: collapse; width: 100%; margin-top: 12px; }
th, td { border: 1px solid #ccc; padding: 6px 8px; text-align: left; }
th { background: #f2f2f2; }
.top { display: flex; justify-content: space-between; align-items: center; }
label { margin-right: 14px; }
.error { color: #a33; }
textarea { width: 400px; height: 70px; }
"""


@app.get("/logo.png")
def logo():
    return FileResponse("GraziosoSalvareLogo.png")


@app.get("/", response_class=HTMLResponse)
def home(request: Request, profile: str = "All", animal_id: str = "", error: str = ""):
    user = current_user(request)
    if user is None:
        return HTMLResponse(render_login(bad_login=error == "1"))

    if profile not in FILTERS:
        profile = "All"

    animals = []
    db_error = False
    note_info = None
    try:
        db = get_db(request)
        animals = animals_for(db, profile)
        if animal_id:
            note_info = {"animal_id": animal_id, "items": db.get_notes(animal_id)}
    except Exception:
        db_error = True

    return HTMLResponse(render_page(user, profile, animals, note_info, db_error))


@app.post("/login")
async def login(request: Request):
    form = await request.form()
    username = (form.get("username") or "").strip()
    password = form.get("password") or ""
    account = users().get(username)
    if account is None or not password_matches(password, account["password"]):
        return RedirectResponse("/?error=1", status_code=303)
    request.session["username"] = username
    request.session["role"] = account["role"]
    return RedirectResponse("/", status_code=303)


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)


@app.get("/animals")
def list_animals(request: Request, profile: str):
    require_login(request)
    try:
        build_filter(profile)
    except ValueError:
        raise HTTPException(status_code=400, detail="Unknown profile")
    if profile == "All":
        items = get_db(request).read({}, limit=PAGE_LIMIT)
    else:
        dogs = get_db(request).read({"animal_type": "Dog"})
        items, _checked = rank_animals(dogs, profile)
    return {"profile": profile, "items": items}


async def read_note_fields(request: Request):
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        body = await request.json()
        if not isinstance(body, dict) or not set(body).issubset({"animal_id", "text", "profile"}):
            raise HTTPException(status_code=422, detail="Unexpected fields")
        return body.get("animal_id", ""), body.get("text", ""), body.get("profile", "All")

    form = await request.form()
    return form.get("animal_id", ""), form.get("text", ""), form.get("profile", "All")


@app.post("/notes")
async def save_note(request: Request):
    user = require_login(request)
    if user["role"] not in ("coordinator", "admin"):
        raise HTTPException(status_code=403, detail="Viewers cannot add notes")

    animal_id, text, profile = await read_note_fields(request)
    text = text.strip()
    if profile not in FILTERS:
        profile = "All"
    if not animal_id or not text:
        raise HTTPException(status_code=422, detail="A note needs an animal id and some text")
    if not re.fullmatch(r"[A-Za-z0-9-]+", animal_id):
        raise HTTPException(status_code=422, detail="Bad animal id")
    if len(text) > 500:
        raise HTTPException(status_code=422, detail="Notes are limited to 500 characters")

    get_db(request).add_note(animal_id, user["username"], text)

    # The HTML form should go back to the page. A JSON client gets a small response.
    if "application/json" in request.headers.get("content-type", ""):
        return {"saved": True, "animal_id": animal_id}
    return RedirectResponse(f"/?profile={profile}&animal_id={animal_id}", status_code=303)


@app.post("/animals")
async def create_animal(request: Request):
    require_admin(request)
    body = await request.json()
    if not isinstance(body, dict) or not set(body).issubset(ANIMAL_FIELDS):
        raise HTTPException(status_code=422, detail="Unexpected fields")
    for field in ("animal_id", "animal_type", "breed", "sex_upon_outcome", "age_upon_outcome_in_weeks"):
        if field not in body:
            raise HTTPException(status_code=422, detail="Missing " + field)
    get_db(request).create(dict(body))
    return {"created": body["animal_id"]}


@app.put("/animals/{animal_id}")
async def update_animal(animal_id: str, request: Request):
    require_admin(request)
    body = await request.json()
    if not isinstance(body, dict) or not body or not set(body).issubset(ANIMAL_FIELDS - {"animal_id"}):
        raise HTTPException(status_code=422, detail="Unexpected fields")
    result = get_db(request).update({"animal_id": animal_id}, {"$set": body})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="No animal with that id")
    return {"updated": animal_id}


@app.delete("/animals/{animal_id}")
def delete_animal(animal_id: str, request: Request):
    require_admin(request)
    result = get_db(request).delete({"animal_id": animal_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="No animal with that id")
    return {"deleted": animal_id}
