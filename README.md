# AI Friends

AI Friends is a full-stack AI chat app built with:

- Backend: Django + Django REST Framework
- Frontend: Vue 3 + Vite

The current chat experience is text-only.

## Project Structure

- `backend/`: Django API server
- `frontend/`: Vue web app

## Quick Start

### 1) Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Backend environment variables (`backend/.env`):

- `SECRET_KEY`: Django secret key
- `DEBUG`: `True` or `False`
- `ALLOWED_HOSTS`: comma-separated host list
- `COOKIE_SECURE`: `False` for local HTTP, `True` for HTTPS
- `CORS_ALLOWED_ORIGINS`: comma-separated frontend origins
- `API_KEY`: model API key
- `API_BASE`: OpenAI-compatible base URL

### 2) Frontend

```bash
cd frontend
npm install
cp .env.example .env.development
npm run dev
```

Frontend environment variables (`frontend/.env.development`):

- `VITE_API_BASE_URL`: backend base URL (default: `http://127.0.0.1:8000`)

### 3) Open the App

- Frontend: `http://127.0.0.1:5173`
- Backend API: `http://127.0.0.1:8000`

## Notes

- Media files are served from `/media/` in development mode.
- Refresh token is stored in an `HttpOnly` cookie.
- For production, set `DEBUG=False`, `COOKIE_SECURE=True`, and proper `ALLOWED_HOSTS` / `CORS_ALLOWED_ORIGINS`.

## API Response Contract

All API endpoints return a unified JSON structure:

- Success: `{"result":"success","request_id":"...","...": "..."}`
- Error: `{"result":"error","error_code":"...","message":"...","request_id":"..."}`

Common error codes:

- `INVALID_PARAMS`: request validation failed
- `AUTH_EXPIRED` / `AUTH_REQUIRED`: login state invalid or expired
- `INVALID_CREDENTIALS`: username or password is incorrect
- `USERNAME_EXISTS`: username is already taken
- `CHARACTER_NOT_FOUND` / `FRIEND_NOT_FOUND`: target resource does not exist
- `UPSTREAM_CONFIG_MISSING` / `UPSTREAM_INIT_FAILED` / `UPSTREAM_ERROR`: model service issue
- `INTERNAL_ERROR`: server-side unexpected exception

Character detail API (`/api/create/character/get_single/`) no longer returns raw `api_key`.
It now returns:

- `api_key_masked`: masked value for display only
- `has_api_key`: whether a key is configured
