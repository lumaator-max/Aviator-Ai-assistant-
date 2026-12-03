# AVIATOR AI ASSISTANT

A full-stack dashboard for ethically collecting, analysing, visualising and evaluating historical Aviator-style multiplier observations.

## Important limitation

This application does **not** access proprietary live game systems and does not claim that historical sequences predict future random outcomes. It clearly distinguishes empirical frequencies from future probabilities. Prediction experiments use chronological splits and are not a betting tool.

## Structure

- `frontend/` — React + Vite + Tailwind dashboard
- `backend/` — FastAPI API, SQLite persistence and analysis modules
- `docs/` — setup and deployment documentation

## Quick start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open the Vite URL, normally http://localhost:5173.

Set `VITE_API_BASE_URL=http://localhost:8000` in `frontend/.env`.

## Testing

```bash
cd backend
pytest
```

## Telegram

Telegram integration is intentionally opt-in. Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in the backend environment. Never place secrets in frontend environment variables or commit `.env` files.
