import pytest
from fastapi.testclient import TestClient
import os
import tempfile

os.environ["DB_PATH"] = tempfile.mktemp(suffix=".db")

from api.main import app
from models.database import init_db

init_db()
client = TestClient(app)


def test_root():
    r = client.get("/")
    assert r.status_code == 200


def test_create_and_list_item():
    r = client.post("/items/", json={"name": "MacBook Pro", "category": "PC", "quantity": 3})
    assert r.status_code == 201
    data = r.json()
    assert data["name"] == "MacBook Pro"
    assert data["quantity"] == 3

    r = client.get("/items/")
    assert r.status_code == 200
    assert any(i["name"] == "MacBook Pro" for i in r.json())


def test_loan_and_return():
    r = client.post("/items/", json={"name": "Projector", "quantity": 2})
    item_id = r.json()["id"]

    r = client.post("/loans/", json={"item_id": item_id, "borrower_name": "Tanaka", "quantity": 1})
    assert r.status_code == 201
    loan_id = r.json()["id"]

    r = client.get("/loans/active")
    assert any(l["id"] == loan_id for l in r.json())

    r = client.patch(f"/loans/{loan_id}/return")
    assert r.status_code == 200
    assert r.json()["returned_at"] is not None


def test_over_loan_rejected():
    r = client.post("/items/", json={"name": "Tablet", "quantity": 1})
    item_id = r.json()["id"]

    client.post("/loans/", json={"item_id": item_id, "borrower_name": "A"})
    r = client.post("/loans/", json={"item_id": item_id, "borrower_name": "B"})
    assert r.status_code == 400


def test_item_status():
    r = client.post("/items/", json={"name": "Camera", "quantity": 2})
    item_id = r.json()["id"]

    client.post("/loans/", json={"item_id": item_id, "borrower_name": "Kenji", "quantity": 1})

    r = client.get(f"/items/{item_id}/status")
    assert r.status_code == 200
    data = r.json()
    assert data["loaned_quantity"] == 1
    assert data["available_quantity"] == 1
