# 🐇 Internet Rabbit Hole Explorer  —  Flask Edition

A full-stack web application to **discover fascinating random topics** online
and **never lose track** of your rabbit hole journeys.

Built with **Python + Flask** (no FastAPI, no JavaScript framework).

---

## 📁 Project Structure

```
rabbit_hole_flask/
├── api/
│   ├── main.py               # Flask app factory & route registration
│   ├── database.py           # SQLAlchemy db object + init_db()
│   ├── requirements.txt      # Python dependencies (Flask only)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── topic_model.py    # Topic table
│   │   ├── session_model.py  # Session table
│   │   └── bookmark_model.py # Bookmark table
│   └── routers/
│       ├── __init__.py
│       ├── topics.py         # Blueprint  /api/topics
│       ├── sessions.py       # Blueprint  /api/sessions
│       ├── bookmarks.py      # Blueprint  /api/bookmarks
│       └── search.py         # Blueprint  /api/search  (Wikipedia + random)
├── frontend/
│   ├── templates/
│   │   └── index.html        # Jinja2 main page
│   └── static/
│       ├── css/style.css     # Dark immersive theme
│       └── js/app.js         # Vanilla JS frontend
└── run.py                    # ← START HERE
```

---

## 🚀 Steps to Run

### Step 1 — Make sure Python 3.10+ is installed
```bash
python --version
```

### Step 2 — Open a terminal inside the project folder
```bash
cd rabbit_hole_flask
```

### Step 3 — Create a virtual environment
```bash
python -m venv venv
```

### Step 4 — Activate the virtual environment

**Windows (Command Prompt):**
```
venv\Scripts\activate
```

**Windows (PowerShell):**
```
venv\Scripts\Activate.ps1
```

**Mac / Linux:**
```bash
source venv/bin/activate
```

### Step 5 — Install dependencies
```bash
pip install -r api/requirements.txt
```

### Step 6 — Run the application
```bash
python run.py
```

### Step 7 — Open in browser
```
http://localhost:8000
```

---

## 🌟 Features

| Feature | Description |
|---|---|
| 🔭 **Explore** | Search Wikipedia live or press Random |
| 🎲 **Random Rabbit Hole** | Discover something surprising instantly |
| 🐇 **Rabbit Holes** | Each topic suggests related deep-dives |
| 🗺️ **Sessions** | Organise explorations into named journeys |
| 📚 **Topics** | Save & filter all your discoveries |
| 🔖 **Bookmarks** | Quick-save URLs for later reading |
| 📊 **Stats** | Charts of categories & rabbit depth |

---

## 🔌 Flask API Endpoints

| Method | URL | Description |
|---|---|---|
| GET | `/` | Serves the frontend |
| GET | `/health` | Health check |
| GET | `/api/topics/` | List topics |
| POST | `/api/topics/` | Create topic |
| GET | `/api/topics/<id>` | Get one topic |
| PUT | `/api/topics/<id>` | Update topic |
| DELETE | `/api/topics/<id>` | Delete topic |
| GET | `/api/topics/stats/categories` | Category chart data |
| GET | `/api/topics/stats/depth` | Depth chart data |
| GET | `/api/sessions/` | List sessions |
| POST | `/api/sessions/` | Create session |
| PUT | `/api/sessions/<id>` | Update session |
| DELETE | `/api/sessions/<id>` | Delete session |
| POST | `/api/sessions/<id>/complete` | Complete session |
| GET | `/api/bookmarks/` | List bookmarks |
| POST | `/api/bookmarks/` | Create bookmark |
| PUT | `/api/bookmarks/<id>` | Update bookmark |
| DELETE | `/api/bookmarks/<id>` | Delete bookmark |
| GET | `/api/search/random` | Random curated topic |
| GET | `/api/search/wikipedia?q=...` | Wikipedia search |
| GET | `/api/search/wikipedia/summary?title=...` | Article summary |
| GET | `/api/search/categories` | Available categories |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | **Flask 3** |
| ORM | **Flask-SQLAlchemy** |
| Database | **SQLite** (auto-created, zero config) |
| CORS | **Flask-CORS** |
| External data | **Wikipedia REST API** (free, no API key) |
| Frontend | Vanilla **HTML + CSS + JavaScript** |
| HTTP (search) | Python stdlib `urllib` (no extra deps) |

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: flask` | Run `pip install -r api/requirements.txt` with venv active |
| Port 8000 already in use | Change `port=8000` in `run.py` to `5000` or any free port |
| Wikipedia search fails | Check your internet connection |
| Database error | Delete `api/rabbit_hole.db` and restart — it will be recreated |
