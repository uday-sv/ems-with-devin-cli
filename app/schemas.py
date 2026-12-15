"""Pydantic v2 schemas for the employee management API."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EmployeeBase(BaseModel):
    """Shared fields for employee payloads."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=18, le=100)
    department: str = Field(..., min_length=1, max_length=100)
    salary: float = Field(..., gt=0, allow_inf_nan=False)


class EmployeeCreate(EmployeeBase):
    """Payload for creating an employee. All fields required."""


class EmployeeUpdate(BaseModel):
    """Payload for partial updates (PUT/PATCH). All fields optional."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    age: int | None = Field(default=None, ge=18, le=100)
    department: str | None = Field(default=None, min_length=1, max_length=100)
    salary: float | None = Field(default=None, gt=0, allow_inf_nan=False)


class Employee(EmployeeBase):
    """Stored employee with server-assigned id."""

    id: int
