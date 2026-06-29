# FastAPI Task

## Project Overview

FastAPI Task is a production-ready REST API built with [FastAPI](https://fastapi.tiangolo.com/) and Python 3.10+. It provides two core feature sets: a complete user authentication system (signup and JWT-based login) backed by a PostgreSQL database, and a public 7-day weather forecast endpoint powered by the free [Open-Meteo API](https://open-meteo.com/). All database credentials and JWT configuration are stored in `config.json` — no secrets are hard-coded anywhere in the Python source. Tables are created automatically on first run; no database migration tool is required.

---

## Prerequisites

| Requirement | Version / Notes |
|---|---|
| Python | 3.10 or higher (tested on 3.14) |
| PostgreSQL | Running locally (or on a reachable host) |
| Database | A database named `fastapi_db` must be created before starting |

---

## Database Setup

Connect to PostgreSQL and run:

```sql
CREATE DATABASE fastapi_db;
```

That is the only manual database step. All tables are auto-created when the server starts.

---

## Setup Steps

### 1 — Clone the repository

```bash
git clone https://github.com/<your-username>/fastapi-task.git
cd fastapi-task
```

### 2 — Create a virtual environment

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows (PowerShell) — create venv one level up so it is reusable
cd ..
python -m venv venv
cd fastapi-task
```

### 3 — Install dependencies

```bash
# Linux / macOS
pip install -r requirements.txt

# Windows (using the venv pip directly)
..\venv\Scripts\pip.exe install -r requirements.txt
```

### 4 — Configure `config.json`

Edit `config.json` in the project root and fill in your real PostgreSQL credentials and a strong JWT secret key:

```json
{
  "database": {
    "host": "localhost",
    "port": 5432,
    "name": "fastapi_db",
    "user": "postgres",
    "password": "your_actual_password"
  },
  "jwt": {
    "secret_key": "run: python -c \"import secrets; print(secrets.token_hex(32))\"",
    "algorithm": "HS256",
    "access_token_expire_minutes": 30
  }
}
```

> **Important**: `config.json` is listed in `.gitignore` — never commit it with real credentials.

### 5 — Run the server

```bash
# Linux / macOS (venv activated)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Windows (calling venv uvicorn directly — most reliable)
..\venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
```

The API is available at: `http://127.0.0.1:8000`  
Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

## API Routes

### 1. POST `/auth/signup` — Register a new user

**Description**: Creates a new user account. Returns the created user (without the password) with HTTP 201.

**Request body (JSON)**:
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "Test@1234"
}
```

**Success response (HTTP 201)**:
```json
{
  "id": 1,
  "username": "newuser",
  "email": "newuser@example.com",
  "created_at": "2026-06-29T10:24:42.017662"
}
```

**Error — email already registered (HTTP 400)**:
```json
{
  "detail": "Email already registered"
}
```

**CURL — Linux/macOS**:
```bash
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"username": "newuser", "email": "newuser@example.com", "password": "Test@1234"}'
```

**CURL — Windows PowerShell** (use `Invoke-RestMethod`):
```powershell
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/auth/signup" `
  -ContentType "application/json" `
  -Body '{"username": "newuser", "email": "newuser@example.com", "password": "Test@1234"}'
```

---

### 2. POST `/auth/login` — Authenticate and receive a JWT

**Description**: Authenticates a user with email and password. Returns a JWT bearer token on success.

**Request body (JSON)**:
```json
{
  "email": "newuser@example.com",
  "password": "Test@1234"
}
```

**Success response (HTTP 200)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error — invalid credentials (HTTP 401)**:
```json
{
  "detail": "Invalid credentials"
}
```

**CURL — Linux/macOS**:
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "newuser@example.com", "password": "Test@1234"}'
```

**CURL — Windows PowerShell**:
```powershell
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/auth/login" `
  -ContentType "application/json" `
  -Body '{"email": "newuser@example.com", "password": "Test@1234"}'
```

---

### 3. GET `/weather/forecast` — 7-day weather forecast

**Description**: Returns a 7-day weather forecast from Open-Meteo. No authentication required. Uses WMO weather interpretation codes.

**Query parameters**:

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `date` | string | **Yes** | — | Start date — **must be today or a future date** (YYYY-MM-DD) |
| `latitude` | float | No | `33.6844` | Decimal latitude (default: Islamabad) |
| `longitude` | float | No | `73.0479` | Decimal longitude (default: Islamabad) |

**Success response (HTTP 200)**:
```json
{
  "location": {
    "latitude": 33.6844,
    "longitude": 73.0479
  },
  "forecast_period": {
    "start": "2026-06-29",
    "end": "2026-07-05"
  },
  "daily": [
    {
      "date": "2026-06-29",
      "max_temp_c": 40.1,
      "min_temp_c": 29.8,
      "precipitation_mm": 0.0,
      "windspeed_kmh": 13.0,
      "weather_code": 95,
      "weather_description": "Thunderstorm"
    }
  ]
}
```

**Error — invalid date format (HTTP 422)**:
```json
{
  "detail": "Invalid date format 'not-a-date'. Expected YYYY-MM-DD (e.g. 2026-06-29)."
}
```

**Error — weather service unavailable (HTTP 502)**:
```json
{
  "detail": "Weather service unavailable"
}
```

**CURL — Linux/macOS**:
```bash
curl "http://localhost:8000/weather/forecast?date=2026-06-29&latitude=33.6844&longitude=73.0479"
```

**CURL — Windows PowerShell**:
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/weather/forecast?date=2026-06-29&latitude=33.6844&longitude=73.0479"
```

---

## CURL Examples — Quick Copy-Paste

### Linux / macOS

```bash
# 1. Signup
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"username": "newuser", "email": "newuser@example.com", "password": "Test@1234"}'

# 2. Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "newuser@example.com", "password": "Test@1234"}'

# 3. Weather forecast (replace date with today or a future date)
curl "http://localhost:8000/weather/forecast?date=2026-06-29&latitude=33.6844&longitude=73.0479"
```

### Windows — PowerShell

```powershell
# 1. Signup
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/auth/signup" `
  -ContentType "application/json" `
  -Body '{"username": "newuser", "email": "newuser@example.com", "password": "Test@1234"}'

# 2. Login
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/auth/login" `
  -ContentType "application/json" `
  -Body '{"email": "newuser@example.com", "password": "Test@1234"}'

# 3. Weather forecast (replace date with today or a future date)
Invoke-RestMethod -Uri "http://localhost:8000/weather/forecast?date=2026-06-29&latitude=33.6844&longitude=73.0479"
```

---

## Notes

- **Tables auto-created**: `Base.metadata.create_all()` runs on startup — the `users` table is created automatically on first run. No Alembic migration needed.
- **`config.json` is gitignored**: Never commit it with real credentials. Generate a secure JWT secret with `python -c "import secrets; print(secrets.token_hex(32))"`.
- **Passwords with special characters**: If your PostgreSQL password contains `@`, `#`, or `%`, `config.py` automatically URL-encodes it using `urllib.parse.quote_plus` — no manual escaping needed.
- **Weather date must be today or future**: Open-Meteo's forecast API does not serve past dates. Always use today's date or later.
- **Weather codes**: The API uses [WMO Weather Interpretation Codes](https://open-meteo.com/en/docs). A daily code reflects the most severe weather expected at any point in that day.
- **Synchronous code only**: All route handlers use `def` (not `async def`) to remain fully compatible with the synchronous psycopg2 driver.
- **Interactive API docs**: Visit `http://127.0.0.1:8000/docs` (Swagger UI) or `http://127.0.0.1:8000/redoc` after starting the server.
- **No API key needed**: Open-Meteo is completely free with no registration required.
