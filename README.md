# Hello

A simple FastAPI application.

## Project Structure

```
hello/
├── app/
│   └── main.py        # Application entrypoint and routes
├── tests/
│   └── test_main.py   # Endpoint tests
├── requirements.txt
└── README.md
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

API docs available at http://localhost:8000/docs

## Endpoints

| Method | Path       | Description          |
|--------|------------|----------------------|
| GET    | `/`        | Hello world message  |
| GET    | `/health`  | Service health check |
| GET    | `/version` | App version          |

## Tests

```bash
pytest tests/ -v
```
