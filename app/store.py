"""In-memory repository and business logic for employees."""

from __future__ import annotations

import threading

from .schemas import Employee, EmployeeCreate, EmployeeUpdate


class DuplicateEmailError(Exception):
    """Raised when an email is already used by another employee."""


class NotFoundError(Exception):
    """Raised when an employee id does not exist."""


class EmployeeStore:
    """Simple in-memory employee repository.

    Enforces business rules:
    - unique email across employees
    - NotFoundError for missing ids
    - partial update via model_dump(exclude_unset=True)
    - auto-increment integer ids
    """

    def __init__(self) -> None:
        self._employees: dict[int, Employee] = {}
        self._next_id: int = 1
        self._lock = threading.RLock()

    # -- queries ---------------------------------------------------------

    def list_all(self) -> list[Employee]:
        """Return all employees ordered by id."""
        with self._lock:
            return [self._employees[k] for k in sorted(self._employees)]

    def get(self, employee_id: int) -> Employee:
        """Return the employee or raise NotFoundError."""
        with self._lock:
            try:
                return self._employees[employee_id]
            except KeyError:
                raise NotFoundError(
                    f"Employee with id {employee_id} not found"
                ) from None

    # -- mutations -------------------------------------------------------

    def create(self, data: EmployeeCreate) -> Employee:
        """Create a new employee with an auto-incremented id."""
        with self._lock:
            self._ensure_email_unique(data.email)
            employee = Employee(id=self._next_id, **data.model_dump())
            self._employees[employee.id] = employee
            self._next_id += 1
            return employee

    def update(self, employee_id: int, data: EmployeeUpdate) -> Employee:
        """Apply only explicitly-provided fields; email stays unique.

        Rebuilding the Employee revalidates the merged record, so an
        explicit null (or otherwise invalid value) raises ValidationError.
        """
        with self._lock:
            current = self.get(employee_id)
            changes = data.model_dump(exclude_unset=True)
            updated = Employee(
                id=employee_id,
                **{**current.model_dump(exclude={"id"}), **changes},
            )
            if updated.email.casefold() != current.email.casefold():
                self._ensure_email_unique(
                    updated.email, exclude_id=employee_id
                )
            self._employees[employee_id] = updated
            return updated

    def delete(self, employee_id: int) -> None:
        """Delete the employee or raise NotFoundError."""
        with self._lock:
            self.get(employee_id)
            del self._employees[employee_id]

    def reset(self) -> None:
        """Clear all state (for test isolation)."""
        with self._lock:
            self._employees.clear()
            self._next_id = 1

    # -- internals -------------------------------------------------------

    def _ensure_email_unique(
        self, email: str, exclude_id: int | None = None
    ) -> None:
        normalized = email.casefold()
        for emp in self._employees.values():
            if emp.id == exclude_id:
                continue
            if emp.email.casefold() == normalized:
                raise DuplicateEmailError(
                    f"Email '{email}' is already in use"
                )


# Module-level shared instance used by the API layer.
store = EmployeeStore()
