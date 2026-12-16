# tests/

Automated tests for the API, written with **pytest** and FastAPI's
`TestClient`. They call the API exactly like a real user would, without
needing a running server.

## What's covered (`test_employees.py`)

- Creating employees and auto-incrementing IDs
- Rejecting bad input (missing fields, bad emails, wrong ages, empty names)
- Rejecting duplicate emails with HTTP 409
- Getting, updating (full and partial), and deleting employees
- Correct 404s for unknown IDs
- Pagination (`limit` / `offset`), docs page, PATCH support
- Edge cases found in security review: `null` fields, `NaN`/infinite salaries,
  reusing an email after the owner is deleted

A fixture resets the store before and after every test so tests don't
affect each other.

## Run

```bash
.venv/bin/pytest -v
```
