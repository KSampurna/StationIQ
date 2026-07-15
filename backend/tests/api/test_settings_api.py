from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_get_store_info(client):
    resp = await client.get("/api/v1/settings/store-info")
    assert resp.status_code == 200
    body = resp.json()
    assert body["storeName"] == "StationIQ"
    assert "upi" in body["acceptedPaymentMethods"]


@pytest.mark.asyncio
async def test_update_store_info_is_stubbed_and_requires_admin(client):
    resp = await client.put("/api/v1/settings/store-info", json={"storeName": "New Name"})
    # No auth token presented -> the require_role dependency runs before the handler body.
    assert resp.status_code == 403
