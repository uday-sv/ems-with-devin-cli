# app/

The actual API code. Three files, each with one job:

- **`schemas.py`** — describes what an employee looks like (name, email, age,
  department, salary) and the validation rules, using Pydantic. Bad data is
  rejected here before it reaches the rest of the app.
- **`store.py`** — the storage layer. Keeps employees in a Python dictionary,
  gives each one an auto-incrementing ID, and enforces business rules like
  "no two employees may share the same email". It is thread-safe and has a
  `reset()` method used by tests.
- **`main.py`** — the HTTP layer. Defines the FastAPI routes
  (`POST/GET/PUT/PATCH/DELETE /employees`), turns store errors into the right
  HTTP status codes (404, 409, 422), and serves docs at `/docs`.
