"""Smoke tests for stubbed modules: real route/method exists, returns the 501 envelope
`{"error": {"code": "NOT_IMPLEMENTED", "message", "details": {"seeAlso": ...}}}`.
"""
from __future__ import annotations

import uuid

import pytest


def _assert_not_implemented(resp) -> None:
    assert resp.status_code == 501
    body = resp.json()
    assert body["error"]["code"] == "NOT_IMPLEMENTED"
    assert "seeAlso" in body["error"]["details"]


@pytest.mark.asyncio
async def test_auth_login_stub(client):
    resp = await client.post("/api/v1/auth/login", json={"email": "a@b.com", "password": "x"})
    _assert_not_implemented(resp)


@pytest.mark.asyncio
async def test_auth_me_stub(client):
    resp = await client.get("/api/v1/auth/me")
    _assert_not_implemented(resp)


@pytest.mark.asyncio
async def test_orders_place_order_stub(client):
    resp = await client.post(
        "/api/v1/orders",
        json={
            "shippingAddressId": str(uuid.uuid4()),
            "billingAddressId": str(uuid.uuid4()),
            "paymentMethod": "cod",
        },
    )
    _assert_not_implemented(resp)


@pytest.mark.asyncio
async def test_payments_webhook_stub(client):
    resp = await client.post("/api/v1/payments/webhook")
    _assert_not_implemented(resp)


@pytest.mark.asyncio
async def test_customers_me_stub(client):
    resp = await client.get("/api/v1/customers/me")
    _assert_not_implemented(resp)


@pytest.mark.asyncio
async def test_reports_sales_requires_role_before_stub_body(client):
    resp = await client.get("/api/v1/reports/sales")
    assert resp.status_code == 403  # require_role gate runs before the 501 handler body


@pytest.mark.asyncio
async def test_healthz(client):
    resp = await client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_openapi_schema_is_generated(client):
    resp = await client.get("/api/openapi.json")
    assert resp.status_code == 200
    spec = resp.json()
    assert "/api/v1/products" in spec["paths"]
    assert "/api/v1/chat/sessions" in spec["paths"]
