"""Tests for the employee management FastAPI application."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.store import store

VALID_PAYLOAD = {
    "name": "Alice Smith",
    "email": "alice@example.com",
    "age": 30,
    "department": "Engineering",
    "salary": 75000.0,
}


@pytest.fixture
def client():
    store.reset()
    yield TestClient(app)
    store.reset()


def create_employee(client, **overrides):
    payload = {**VALID_PAYLOAD, **overrides}
    return client.post("/employees", json=payload)


# --------------------------------------------------------------------------
# POST /employees
# --------------------------------------------------------------------------


class TestCreateEmployee:
    def test_create_returns_201_with_id_and_all_fields(self, client):
        resp = create_employee(client)
        assert resp.status_code == 201
        body = resp.json()
        assert body["id"] == 1
        for key, value in VALID_PAYLOAD.items():
            assert body[key] == value

    def test_second_employee_gets_incremented_id(self, client):
        first = create_employee(client)
        second = create_employee(
            client, email="bob@example.com", name="Bob"
        )
        assert first.status_code == 201
        assert second.status_code == 201
        assert first.json()["id"] == 1
        assert second.json()["id"] == 2

    @pytest.mark.parametrize(
        "missing_field",
        ["name", "email", "age", "department", "salary"],
    )
    def test_missing_required_field_returns_422(
        self, client, missing_field
    ):
        payload = {k: v for k, v in VALID_PAYLOAD.items()
                   if k != missing_field}
        resp = client.post("/employees", json=payload)
        assert resp.status_code == 422

    @pytest.mark.parametrize(
        "override",
        [
            {"name": ""},
            {"name": "   "},
            {"name": "x" * 101},
            {"email": "not-an-email"},
            {"email": ""},
            {"age": 17},
            {"age": 101},
            {"age": "not-a-number"},
            {"salary": 0},
            {"salary": -100},
            {"department": ""},
            {"department": "   "},
        ],
    )
    def test_invalid_values_return_422(self, client, override):
        resp = create_employee(client, **override)
        assert resp.status_code == 422

    def test_empty_body_returns_422(self, client):
        resp = client.post("/employees", json={})
        assert resp.status_code == 422

    def test_duplicate_email_returns_409(self, client):
        assert create_employee(client).status_code == 201
        resp = create_employee(client, name="Alice Clone")
        assert resp.status_code == 409

    def test_duplicate_email_case_insensitive(self, client):
        assert create_employee(client).status_code == 201
        resp = create_employee(client, email="ALICE@example.com")
        assert resp.status_code == 409


# --------------------------------------------------------------------------
# GET /employees
# --------------------------------------------------------------------------


class TestListEmployees:
    def test_empty_list_initially(self, client):
        resp = client.get("/employees")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_reflects_created_employees(self, client):
        create_employee(client)
        create_employee(client, email="bob@example.com", name="Bob")
        resp = client.get("/employees")
        assert resp.status_code == 200
        body = resp.json()
        assert len(body) == 2
        assert [e["id"] for e in body] == [1, 2]
        assert body[0]["email"] == "alice@example.com"
        assert body[1]["email"] == "bob@example.com"


# --------------------------------------------------------------------------
# GET /employees/{id}
# --------------------------------------------------------------------------


class TestGetEmployee:
    def test_get_existing_employee(self, client):
        created = create_employee(client).json()
        resp = client.get(f"/employees/{created['id']}")
        assert resp.status_code == 200
        assert resp.json() == created

    def test_unknown_id_returns_404(self, client):
        resp = client.get("/employees/999")
        assert resp.status_code == 404

    def test_non_integer_id_returns_422(self, client):
        resp = client.get("/employees/abc")
        assert resp.status_code == 422


# --------------------------------------------------------------------------
# PUT /employees/{id}
# --------------------------------------------------------------------------


class TestUpdateEmployee:
    def test_full_update(self, client):
        created = create_employee(client).json()
        new_data = {
            "name": "Alice Jones",
            "email": "alice.jones@example.com",
            "age": 45,
            "department": "Management",
            "salary": 95000.0,
        }
        resp = client.put(
            f"/employees/{created['id']}", json=new_data
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["id"] == created["id"]
        for key, value in new_data.items():
            assert body[key] == value

    def test_partial_update_leaves_other_fields_unchanged(self, client):
        created = create_employee(client).json()
        resp = client.put(
            f"/employees/{created['id']}", json={"salary": 88000.0}
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["salary"] == 88000.0
        for key in ("name", "email", "age", "department"):
            assert body[key] == created[key]

    def test_unknown_id_returns_404(self, client):
        resp = client.put("/employees/999", json={"salary": 100.0})
        assert resp.status_code == 404

    def test_update_to_another_employees_email_returns_409(self, client):
        create_employee(client)
        second = create_employee(
            client, email="bob@example.com", name="Bob"
        ).json()
        resp = client.put(
            f"/employees/{second['id']}",
            json={"email": "alice@example.com"},
        )
        assert resp.status_code == 409

    def test_update_own_email_case_variant_is_allowed(self, client):
        created = create_employee(client).json()
        resp = client.put(
            f"/employees/{created['id']}",
            json={"email": "ALICE@example.com"},
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "ALICE@example.com"

    @pytest.mark.parametrize(
        "override",
        [
            {"name": ""},
            {"name": "x" * 101},
            {"email": "bad-email"},
            {"age": 10},
            {"age": 200},
            {"salary": 0},
            {"salary": -5},
            {"department": ""},
        ],
    )
    def test_invalid_values_return_422(self, client, override):
        created = create_employee(client).json()
        resp = client.put(
            f"/employees/{created['id']}", json=override
        )
        assert resp.status_code == 422


# --------------------------------------------------------------------------
# DELETE /employees/{id}
# --------------------------------------------------------------------------


class TestDeleteEmployee:
    def test_delete_returns_204(self, client):
        created = create_employee(client).json()
        resp = client.delete(f"/employees/{created['id']}")
        assert resp.status_code == 204
        assert resp.content == b""

    def test_second_delete_returns_404(self, client):
        created = create_employee(client).json()
        assert (
            client.delete(f"/employees/{created['id']}").status_code
            == 204
        )
        assert (
            client.delete(f"/employees/{created['id']}").status_code
            == 404
        )

    def test_deleted_employee_get_returns_404(self, client):
        created = create_employee(client).json()
        client.delete(f"/employees/{created['id']}")
        resp = client.get(f"/employees/{created['id']}")
        assert resp.status_code == 404

    def test_unknown_id_returns_404(self, client):
        resp = client.delete("/employees/999")
        assert resp.status_code == 404

    def test_delete_removes_from_list(self, client):
        created = create_employee(client).json()
        client.delete(f"/employees/{created['id']}")
        assert client.get("/employees").json() == []


# --------------------------------------------------------------------------
# Docs / OpenAPI
# --------------------------------------------------------------------------


class TestDocs:
    def test_openapi_json_available_and_lists_employee_paths(
        self, client
    ):
        resp = client.get("/openapi.json")
        assert resp.status_code == 200
        paths = resp.json()["paths"]
        assert "/employees" in paths
        assert "/employees/{employee_id}" in paths

    def test_docs_page_available(self, client):
        resp = client.get("/docs")
        assert resp.status_code == 200


# --------------------------------------------------------------------------
# Regression tests for security-review findings
# --------------------------------------------------------------------------


class TestExplicitNullUpdate:
    def test_null_field_returns_422_and_leaves_data_intact(self, client):
        created = create_employee(client).json()
        resp = client.put(
            f"/employees/{created['id']}", json={"name": None}
        )
        assert resp.status_code == 422
        body = client.get(f"/employees/{created['id']}").json()
        assert body["name"] == VALID_PAYLOAD["name"]

    @pytest.mark.parametrize(
        "field", ["name", "email", "age", "department", "salary"]
    )
    def test_explicit_null_rejected_for_every_field(self, client, field):
        created = create_employee(client).json()
        resp = client.put(
            f"/employees/{created['id']}", json={field: None}
        )
        assert resp.status_code == 422


class TestNonFiniteSalary:
    @pytest.mark.parametrize(
        "raw_salary", ["Infinity", "-Infinity", "NaN", "1e999"]
    )
    def test_non_finite_salary_rejected_on_create(
        self, client, raw_salary
    ):
        resp = client.post(
            "/employees",
            content=(
                '{"name": "Alice", "email": "alice@example.com",'
                ' "age": 30, "department": "Engineering",'
                f' "salary": {raw_salary}}}'
            ),
            headers={"content-type": "application/json"},
        )
        assert resp.status_code == 422

    def test_non_finite_salary_rejected_on_update(self, client):
        created = create_employee(client).json()
        resp = client.put(
            f"/employees/{created['id']}",
            content='{"salary": NaN}',
            headers={"content-type": "application/json"},
        )
        assert resp.status_code == 422
        assert (
            client.get(f"/employees/{created['id']}").json()["salary"]
            == VALID_PAYLOAD["salary"]
        )


class TestPatchEndpoint:
    def test_patch_partial_update(self, client):
        created = create_employee(client).json()
        resp = client.patch(
            f"/employees/{created['id']}", json={"salary": 80000.0}
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["salary"] == 80000.0
        assert body["name"] == VALID_PAYLOAD["name"]

    def test_patch_unknown_id_returns_404(self, client):
        assert client.patch("/employees/999", json={"age": 40}).status_code == 404


class TestListPagination:
    def test_limit_and_offset(self, client):
        for i in range(3):
            create_employee(client, email=f"emp{i}@example.com")
        page = client.get("/employees?limit=2").json()
        assert len(page) == 2
        assert [e["id"] for e in page] == [1, 2]
        rest = client.get("/employees?limit=2&offset=2").json()
        assert [e["id"] for e in rest] == [3]

    def test_invalid_limit_returns_422(self, client):
        assert client.get("/employees?limit=0").status_code == 422


class TestEmailReuseAfterDelete:
    def test_deleted_email_can_be_reused(self, client):
        created = create_employee(client).json()
        assert client.delete(f"/employees/{created['id']}").status_code == 204
        resp = create_employee(client)
        assert resp.status_code == 201
