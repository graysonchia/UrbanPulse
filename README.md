<div align="center">

# UrbanPulse

### Real-time smart-city intelligence for Greater Kuala Lumpur

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Async-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Celery](https://img.shields.io/badge/Celery-Scheduled%20Workers-37814A?logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![License](https://img.shields.io/badge/License-Educational-10B981)](#license)

UrbanPulse combines live sensor telemetry, incident management, WebSockets, scheduled processing, and machine-learning forecasts in one dark operations dashboard.

</div>

---

## What it monitors

| Domain | Signal | Example metadata | Anomaly rule |
|---|---:|---|---|
| Weather | Temperature | Humidity, rainfall, wind speed | Model detection |
| Air quality | PM2.5 | CO₂, NO₂, AQI | PM2.5 above 100 |
| Traffic | Vehicles per 5 min | Speed, congestion, incidents | Severe congestion |
| Energy | kWh consumption | Voltage, current, power factor | Consumption above 400 kWh |

The seeded network contains **20 sensors**, five Greater KL locations, and **4,000 historical readings**.

## System architecture

```mermaid
flowchart LR
    Browser["React + Tailwind dashboard"]
    API["FastAPI REST API"]
    WS["WebSocket /ws/sensors"]
    DB[("PostgreSQL")]
    Redis[("Redis")]
    Beat["Celery Beat"]
    Worker["Celery Worker"]
    Models["ML models"]

    Browser -->|JWT REST requests| API
    Browser <-->|Live updates every 5s| WS
    API --> DB
    WS --> DB
    Beat -->|Scheduled jobs| Redis
    Redis --> Worker
    Worker --> DB
    Worker <--> Models
```

## Data and ML pipeline

```mermaid
flowchart TD
    Sensors["Weather · Air · Traffic · Energy"] --> Simulator["Reading simulator / 30 seconds"]
    Simulator --> Readings[("readings")]
    Simulator -->|Rule anomaly| Alerts[("alerts")]
    Readings --> Detector["Isolation Forest / 60 seconds"]
    Readings --> Energy["Energy forecaster / 5 minutes"]
    Readings --> Traffic["Traffic classifier / 60 seconds"]
    Detector --> Readings
    Energy --> Results[("ml_results")]
    Traffic --> Results
    Readings --> Stream["Live WebSocket stream"]
    Alerts --> Stream
    Results --> Forecast["Forecast dashboard"]
    Stream --> Dashboard["Operations dashboard"]
```

## Dashboard coverage

```mermaid
pie showData
    title Seeded readings by sensor domain
    "Weather" : 1000
    "Air quality" : 1000
    "Traffic" : 1000
    "Energy" : 1000
```

- Live city overview with sensor, alert, and anomaly statistics
- Klang Valley SVG sensor map with anomaly pulse indicators
- Energy and traffic time-series charts
- Filterable sensor registry and expandable reading history
- Quality-scored readings with anomaly filtering and pagination
- Alert acknowledgement and resolution workflow
- 24-hour energy forecasts and traffic congestion predictions
- JWT authentication with protected operator routes

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite, Tailwind CSS, React Router, TanStack Query |
| Visualization | Recharts, Lucide icons, custom SVG map |
| API | FastAPI, Pydantic, JWT, WebSockets |
| Data | PostgreSQL, SQLAlchemy 2 async, Alembic, Asyncpg, Psycopg2 |
| Jobs | Celery, Redis, Celery Beat |
| ML | Scikit-learn, XGBoost, Pandas, NumPy |

## Project structure

```text
UrbanPulse/
├── backend/
│   ├── alembic/              # Database migrations
│   ├── app/
│   │   ├── core/             # Database and JWT security
│   │   ├── models/           # SQLAlchemy models
│   │   ├── routers/          # REST and WebSocket endpoints
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── tasks/            # Celery jobs and ML training
│   │   ├── celery_app.py
│   │   └── main.py
│   ├── seed.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/
│       ├── components/
│       ├── context/
│       ├── hooks/
│       └── pages/
├── models/                   # Trained model artifacts
└── notebooks/
```

## Local setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 14+
- Redis

### 1. Clone and configure PostgreSQL

```powershell
git clone https://github.com/graysonchia/UrbanPulse.git
cd UrbanPulse
createdb -U postgres urbanpulse_db
```

Copy the environment template:

```powershell
Copy-Item backend\.env.example backend\.env
```

Edit `backend/.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/urbanpulse_db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

URL-encode special characters in the database password, for example `@` as `%40`.

### 2. Install and prepare the backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python seed.py
python -m app.tasks.train_models
```

Seed accounts:

| Username | Password |
|---|---|
| `admin` | `password123` |
| `analyst1` | `password123` |
| `analyst2` | `password123` |

### 3. Start the services

Use separate PowerShell terminals, each from `backend/`.

```powershell
# API
uvicorn app.main:app --reload --port 8005
```

```powershell
# Celery worker — solo pool is recommended on Windows
celery -A app.celery_app:celery_app worker --loglevel=info --pool=solo
```

```powershell
# Celery scheduler
celery -A app.celery_app:celery_app beat --loglevel=info
```

Redis must be running before starting Celery.

### 4. Start the frontend

```powershell
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). API documentation is available at [http://localhost:8005/docs](http://localhost:8005/docs).

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Create an operator |
| POST | `/api/auth/login` | Obtain a JWT |
| GET/POST | `/api/sensors` | Query or create sensors |
| GET/POST | `/api/readings` | Query or ingest readings |
| GET | `/api/readings/latest` | Latest reading per sensor |
| GET/PATCH | `/api/alerts` | Query and update alerts |
| GET | `/api/analytics/summary` | Network-wide statistics |
| GET | `/api/analytics/timeseries` | Hourly averages |
| GET | `/api/analytics/ml-results` | Latest model output |
| WS | `/ws/sensors` | Live readings and alert counts |

## Scheduled intelligence

| Interval | Task |
|---:|---|
| 30 seconds | Simulate one reading per active sensor |
| 60 seconds | Detect anomalies in the latest 500 readings |
| 60 seconds | Predict traffic congestion distribution |
| 5 minutes | Forecast the next 24 hours of energy demand |

## Verification

```powershell
cd frontend
npm run lint
npm run build
```

```powershell
cd backend
python -m compileall app
```

## Security notes

- Never commit `backend/.env`.
- Replace the development JWT secret in production.
- Seed credentials are for local demonstration only.
- Restrict CORS origins and use TLS for deployed environments.

## License

Built as an educational smart-city analytics project.
