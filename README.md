# Integrations Technical Assessment

OAuth integration platform supporting HubSpot, Notion, and Airtable.

## Tech Stack

**Frontend**: React + TypeScript + Vite + TailwindCSS  
**Backend**: FastAPI + Redis  
**UI**: shadcn/ui components

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Add your OAuth credentials
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Redis

Start Redis server (required for session storage)

```bash
redis-server
```

## Configuration

Add OAuth credentials to `backend/.env`:

- `HUBSPOT_CLIENT_ID` & `HUBSPOT_CLIENT_SECRET`
- `NOTION_CLIENT_ID` & `NOTION_CLIENT_SECRET`
- `AIRTABLE_CLIENT_ID` & `AIRTABLE_CLIENT_SECRET`

Add backend url to `frontend/.env`:
- `VITE_API_BASE_URL`

## Usage

1. Open http://localhost:5173
2. Select integration type
3. Click "Connect" to authorize
4. Load data from connected platform

## Architecture

- **Frontend**: Form handling with OAuth popup flow
- **Backend**: FastAPI routes for each integration
- **Storage**: Redis for temporary credential storage
- **Security**: OAuth 2.0 with secure callback handling
