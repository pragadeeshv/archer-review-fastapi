# Archer Review - FastAPI User Profile Service

A standalone FastAPI microservice that connects to the existing Archer Review MySQL database and exposes a user profile endpoint.

## Tech Stack

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (async with asyncmy)
- Pydantic v2
- Uvicorn

## Setup

1. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment:

```bash
cp .env.example .env
# Edit .env with your database credentials (same as the Laravel app)
```

4. Run the server:

```bash
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/user/{user_id}/profile` | Fetch user profile with related data |

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
