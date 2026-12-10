# Grazioso Salvare

A small site for filtering shelter dogs by rescue type.

Install:

```text
py -3 -m pip install fastapi uvicorn pymongo python-dotenv python-multipart itsdangerous httpx pytest
```

Put this in `.env`. That file stays off git.

```text
MONGODB_URI=your-atlas-connection-string
SESSION_SECRET=a-long-random-string
VIEWER_PASSWORD=choose-a-password
COORDINATOR_PASSWORD=choose-a-password
ADMIN_PASSWORD=choose-a-password
```

If `atlas-credentials.env` is in this folder, `MONGODB_URI` is read from there too.

Load the sample animals, then start the site:

```text
py -3 seed.py
py -3 -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Sign in as `viewer`, `coordinator`, or `admin` using the passwords in `.env`.

Water, Mountain, and Disaster return the 10 dogs closest to the middle of that age window. All shows every record. Click an animal id to read notes. Coordinators and admins can add notes. Admins can also create, update, and delete animals at `/docs`.

Run the tests with:

```text
py -3 -m pytest test_app.py
```
