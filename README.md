# Employee Management System (EMS)

A small REST API for managing employee records, built with **FastAPI** (Python).
It was built using Devin CLI subagents. Data is kept in memory only — when the
app stops, all records are gone.

## What it does

- `POST /employees` — add a new employee
- `GET /employees` — list employees (supports `offset` and `limit`)
- `GET /employees/{id}` — get one employee
- `PUT` / `PATCH /employees/{id}` — update an employee
- `DELETE /employees/{id}` — remove an employee
- `GET /docs` — interactive API documentation

Rules: name and department are required text, email must be valid and unique,
age must be 18–100, salary must be a positive number.

## Run it

```bash
.venv/bin/uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs

## Test it

```bash
.venv/bin/pytest -v
```

## Folder layout

- `app/` — the API code (routes, data rules, storage)
- `tests/` — automated tests
- `.devin/` — Devin agent profiles and a safety hook that blocks `rm`
