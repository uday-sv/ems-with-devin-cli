# .devin/agents/

Subagent profiles — each file describes a specialist role Devin can launch to
do one kind of job well:

- **`crud-endpoints.md`** — builds FastAPI REST routes with correct HTTP
  methods and status codes, keeping handlers thin
- **`employee-validator.md`** — writes Pydantic schemas and business logic
  (validation rules, storage rules)
- **`pytest-tester.md`** — writes and runs pytest tests against the API and
  reports pass/fail results
- **`security-reviewer.md`** — read-only code review for bugs, security
  issues, and test gaps; cannot modify files
