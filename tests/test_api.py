from datetime import datetime, timedelta, timezone

import jwt
import pytest

from config import settings

PEN = {
    "name": "Pen",
    "description": "Blue ballpoint",
    "price": 2,
    "quantity": 100,
    "category": "Stationery",
}


def test_home_is_public(anonymous):
    assert anonymous.get("/").status_code == 200


def test_wrong_login_is_rejected(anonymous):
    for username, password in [("admin", "wrong"), ("someone", "test-password")]:
        body = {"username": username, "password": password}
        assert anonymous.post("/login", json=body).status_code == 401


@pytest.mark.parametrize("path", ["/products", "/products/1", "/inventory/summary"])
def test_login_is_required(anonymous, path):
    assert anonymous.get(path).status_code == 401


def test_expired_token_is_rejected(anonymous):
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    token = jwt.encode({"sub": "admin", "exp": past}, settings.secret_key, "HS256")
    headers = {"Authorization": f"Bearer {token}"}
    assert anonymous.get("/products", headers=headers).status_code == 401


def test_create_then_read(client, lamp):
    assert client.get(f"/products/{lamp['id']}").json() == lamp


def test_invalid_product_is_rejected(client):
    assert client.post("/products", json={**PEN, "price": 0}).status_code == 422


def test_search_category_and_paging(client, lamp):
    pen = client.post("/products", json=PEN).json()
    assert client.get("/products?search=LED").json() == [lamp]
    assert client.get("/products?category=Stationery").json() == [pen]
    assert client.get("/products?skip=1&limit=1").json() == [pen]
    assert client.get("/products?search=%25").json() == []


def test_put_replaces_every_field(client, lamp):
    response = client.put(f"/products/{lamp['id']}", json=PEN)
    assert response.json() == {"id": lamp["id"], **PEN}


def test_patch_changes_only_sent_fields(client, lamp):
    url = f"/products/{lamp['id']}"
    assert client.patch(url, json={"price": 30}).json() == {**lamp, "price": 30}
    assert client.patch(url, json={}).json() == {**lamp, "price": 30}
    assert client.patch(url, json={"name": None}).status_code == 422


def test_stock_cannot_go_below_zero(client, lamp):
    url = f"/products/{lamp['id']}/stock"
    assert client.post(url, json={"change": -5}).json()["quantity"] == 0
    assert client.post(url, json={"change": -1}).status_code == 409
    assert client.post(url, json={"change": 8}).json()["quantity"] == 8


def test_delete(client, lamp):
    url = f"/products/{lamp['id']}"
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_inventory_reports(client, lamp):
    client.post("/products", json=PEN)
    summary = client.get("/inventory/summary").json()
    assert summary["total_products"] == 2
    assert summary["total_units"] == 105
    assert summary["total_stock_value"] == 372.5
    assert [c["category"] for c in summary["categories"]] == [
        "Home Office",
        "Stationery",
    ]
    assert client.get("/inventory/low-stock").json() == [lamp]


def test_empty_inventory(client):
    assert client.get("/inventory/summary").json()["total_stock_value"] == 0
