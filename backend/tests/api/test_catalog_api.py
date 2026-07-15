"""API tests for catalog endpoints (docs/04-api-specification.md §2-3), httpx.AsyncClient against
the real FastAPI app with fake repositories — no real DB (docs/10-testing-strategy.md §4).
"""
from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_list_products_returns_pagination_envelope(client):
    resp = await client.get("/api/v1/products")
    assert resp.status_code == 200
    body = resp.json()
    assert set(["items", "page", "page_size", "total", "total_pages"]).issubset(body.keys())
    assert body["total"] >= 1
    first = body["items"][0]
    assert "effectivePrice" in first
    assert "availabilityStatus" in first
    assert "discountPercent" in first


@pytest.mark.asyncio
async def test_list_products_filters_by_max_price(client):
    resp = await client.get("/api/v1/products", params={"max_price": 50})
    assert resp.status_code == 200
    body = resp.json()
    assert all(item["price"] <= 50 for item in body["items"])


@pytest.mark.asyncio
async def test_get_product_detail(client, fakes):
    product = fakes.products[0]
    resp = await client.get(f"/api/v1/products/{product.id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == str(product.id)
    assert body["sku"] == product.sku
    assert "images" in body


@pytest.mark.asyncio
async def test_get_product_detail_404(client):
    import uuid

    resp = await client.get(f"/api/v1/products/{uuid.uuid4()}")
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "PRODUCT_NOT_FOUND"


@pytest.mark.asyncio
async def test_list_categories(client, fakes):
    resp = await client.get("/api/v1/categories")
    assert resp.status_code == 200
    names = [c["name"] for c in resp.json()]
    assert "Notebooks" in names


@pytest.mark.asyncio
async def test_list_brands(client, fakes):
    resp = await client.get("/api/v1/brands")
    assert resp.status_code == 200
    names = [b["name"] for b in resp.json()]
    assert "Camlin" in names


@pytest.mark.asyncio
async def test_create_product_stub_returns_501(client):
    resp = await client.post("/api/v1/products", json={})
    assert resp.status_code == 501
    body = resp.json()
    assert body["error"]["code"] == "NOT_IMPLEMENTED"
    assert "seeAlso" in body["error"]["details"]
