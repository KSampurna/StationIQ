"""API tests for the Redis-backed cart (docs/04-api-specification.md §6), guest flow via
`X-Guest-Cart-Id`.
"""
from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_get_cart_requires_guest_header_when_unauthenticated(client):
    resp = await client.get("/api/v1/cart")
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "GUEST_CART_ID_REQUIRED"


@pytest.mark.asyncio
async def test_empty_cart_for_new_guest(client):
    resp = await client.get("/api/v1/cart", headers={"X-Guest-Cart-Id": "11111111-1111-1111-1111-111111111111"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["items"] == []
    assert body["subtotal"] == 0


@pytest.mark.asyncio
async def test_add_item_to_cart(client, fakes):
    headers = {"X-Guest-Cart-Id": "22222222-2222-2222-2222-222222222222"}
    product = fakes.products[0]
    resp = await client.post("/api/v1/cart/items", json={"productId": str(product.id), "quantity": 2}, headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["itemCount"] == 2
    assert body["items"][0]["productId"] == str(product.id)


@pytest.mark.asyncio
async def test_add_item_out_of_stock_returns_409(client, fakes):
    headers = {"X-Guest-Cart-Id": "33333333-3333-3333-3333-333333333333"}
    product = fakes.products[0]
    fakes.stock_repository.set_stock(product.id, available=1)
    resp = await client.post("/api/v1/cart/items", json={"productId": str(product.id), "quantity": 5}, headers=headers)
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "OUT_OF_STOCK"


@pytest.mark.asyncio
async def test_apply_and_remove_coupon(client, fakes):
    headers = {"X-Guest-Cart-Id": "44444444-4444-4444-4444-444444444444"}
    product = max(fakes.products, key=lambda p: p.effective_price)
    await client.post("/api/v1/cart/items", json={"productId": str(product.id), "quantity": 1}, headers=headers)

    resp = await client.post("/api/v1/cart/coupon", json={"code": "WELCOME10"}, headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["couponCode"] == "WELCOME10"
    assert body["discountAmount"] > 0

    resp = await client.request("DELETE", "/api/v1/cart/coupon", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["couponCode"] is None


@pytest.mark.asyncio
async def test_apply_invalid_coupon_returns_400(client, fakes):
    headers = {"X-Guest-Cart-Id": "55555555-5555-5555-5555-555555555555"}
    product = fakes.products[0]
    await client.post("/api/v1/cart/items", json={"productId": str(product.id), "quantity": 1}, headers=headers)
    resp = await client.post("/api/v1/cart/coupon", json={"code": "DOESNOTEXIST"}, headers=headers)
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "INVALID_COUPON"


@pytest.mark.asyncio
async def test_remove_item_from_cart(client, fakes):
    headers = {"X-Guest-Cart-Id": "66666666-6666-6666-6666-666666666666"}
    product = fakes.products[0]
    await client.post("/api/v1/cart/items", json={"productId": str(product.id), "quantity": 1}, headers=headers)
    resp = await client.delete(f"/api/v1/cart/items/{product.id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["items"] == []
