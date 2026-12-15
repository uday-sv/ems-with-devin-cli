"""FastAPI route layer for the employee management REST API."""

import json

from fastapi import FastAPI, HTTPException, Query, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from .schemas import Employee, EmployeeCreate, EmployeeUpdate
from .store import DuplicateEmailError, NotFoundError, store

app = FastAPI(
    title="Employee Management API",
    version="1.0.0",
)


@app.exception_handler(RequestValidationError)
async def request_validation_exception_handler(
    request, exc: RequestValidationError
) -> JSONResponse:
    """Return 422 details with non-serializable values (e.g. non-finite
    float inputs) stringified so the payload stays JSON-safe."""
    details = json.loads(
        json.dumps(exc.errors(), default=str), parse_constant=str
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": details},
    )


@app.get("/")
def root() -> dict:
    """Pointer to the API documentation."""
    return {"message": "Employee Management API", "docs": "/docs"}


@app.post(
    "/employees",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
)
def create_employee(payload: EmployeeCreate) -> Employee:
    try:
        return store.create(payload)
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc


@app.get("/employees", response_model=list[Employee])
def list_employees(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=1000),
) -> list[Employee]:
    return store.list_all()[offset : offset + limit]


@app.get("/employees/{employee_id}", response_model=Employee)
def get_employee(employee_id: int) -> Employee:
    try:
        return store.get(employee_id)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@app.put("/employees/{employee_id}", response_model=Employee)
@app.patch("/employees/{employee_id}", response_model=Employee)
def update_employee(employee_id: int, payload: EmployeeUpdate) -> Employee:
    try:
        return store.update(employee_id, payload)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except DuplicateEmailError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    except ValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=exc.errors(include_context=False, include_url=False),
        ) from exc


@app.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int) -> Response:
    try:
        store.delete(employee_id)
    except NotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
