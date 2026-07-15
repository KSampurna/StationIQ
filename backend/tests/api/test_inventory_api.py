"""API tests for inventory (docs/04-api-specification.md §4). All endpoints require a staff role;
`identity`/`/auth/login` are stubbed in this Phase 1 slice, but `app.core.security` JWT signing is
real, so tests craft a validly-signed token directly to exercise the RBAC-protected read paths.
"""
from __future__ import annotations

import uuid

import pytest

from app.core.security import create_access_token


def _staff_headers(role: str = "manager") -> dict[str, str]:
    token = create_access_token(user_id=str(uuid.uuid4()), role=role)
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_get_stock_requires_auth(client, fakes):
    product = fakes.products[0]
    resp = await client.get(f"/api/v1/inventory/{product.id}")
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_get_stock_as_manager(client, fakes):
    product = fakes.products[0]
    resp = await client.get(f"/api/v1/inventory/{product.id}", headers=_staff_headers("manager"))
    assert resp.status_code == 200
    body = resp.json()
    assert body["productId"] == str(product.id)
    assert body["availabilityStatus"] in ("in_stock", "low_stock", "out_of_stock")


@pytest.mark.asyncio
async def test_get_stock_as_customer_role_forbidden(client, fakes):
    product = fakes.products[0]
    resp = await client.get(f"/api/v1/inventory/{product.id}", headers=_staff_headers("customer"))
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_low_stock_endpoint(client, fakes):
    low_product = fakes.products[0]
    fakes.stock_repository.set_stock(low_product.id, available=2, reorder_threshold=10)
    resp = await client.get("/api/v1/inventory/low-stock", headers=_staff_headers("employee"))
    assert resp.status_code == 200
    body = resp.json()
    assert any(item["productId"] == str(low_product.id) for item in body["items"])


@pytest.mark.asyncio
async def test_stock_adjustment_endpoint_is_stubbed(client, fakes):
    product = fakes.products[0]
    resp = await client.post(f"/api/v1/inventory/{product.id}/adjustments", headers=_staff_headers("manager"))
    assert resp.status_code == 501
