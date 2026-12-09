# Kathmandu Bus Route Finder

An interactive transit route planning application for the Kathmandu Valley. The system finds direct or single-transfer routes between ~300 bus stops using a custom Dijkstra implementation in a FastAPI backend with a PostGIS database, visualised on a Next.js/Leaflet map.

---

## Prerequisites

- Docker Desktop (running)
- Python 3.10+
- Node.js 18+

---

## Setup & Execution

### 1. Database (Docker)

From the repository root:

```bash
docker compose up -d db
```

On a fresh database the schema is applied automatically. To wipe and recreate the database, run `docker compose down -v`.
The draft-route migration `backend/db_init/02_route_drafts.sql` also runs automatically on a fresh database. The command below is only needed for databases created before draft routes were supported:

```bash
psql -d ktm_bus -f backend/db_init/02_route_drafts.sql
```

### 2. Backend (FastAPI)

From the repository root:

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env

# Load the cleaned stop/route datasets into the database
python scripts/load_data.py

# Run the API
uvicorn app.main:app --reload --port 8000
```

- Interactive docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### 3. Frontend (Next.js)

From the repository root, in a new terminal (the API keeps the previous one busy):

```bash
cd frontend

npm install
cp .env.local.example .env.local
npm run dev
```

- Web app: http://localhost:3000

---

## Updating route data

The API reads stops/routes from Postgres and caches the routing graph in memory at startup.
After changing the CSVs and reloading them with `backend/scripts/load_data.py`, rebuild the graph:

```bash
curl -X POST http://localhost:8000/admin/refresh-graph
```

Otherwise the running API keeps serving the previous stop sequences.

---

## Tests

```bash
cd backend
pytest
```

---

## Features

- **Map selection:** choose origin/destination by clicking bus stops on the Leaflet map.
- **Smart pathfinding:** in-memory Dijkstra over a route-expanded graph with a configurable transfer penalty.
- **Walking transfers:** nearby stops (within 200 m) are connected by walk edges.
- **Road-following polylines:** real geometry fetched from OSRM instead of straight lines.
- **Congestion overlay:** stops and legs are coloured by congestion score (visualisation only).
- **Admin mode:** session-based login for adding/editing stops, routes, and stop sequences.
