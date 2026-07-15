"""API tests for the chatbot endpoints (docs/04-api-specification.md §11)."""
from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_start_session_and_send_message_product_search(client):
    resp = await client.post("/api/v1/chat/sessions")
    assert resp.status_code == 200
    session_id = resp.json()["id"]

    resp = await client.post(f"/api/v1/chat/sessions/{session_id}/messages", json={"text": "Do you have A4 notebooks?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["intent"] == "PRODUCT_SEARCH"
    assert body["escalated"] is False
    assert len(body["products"]) >= 1


@pytest.mark.asyncio
async def test_get_messages_history(client):
    resp = await client.post("/api/v1/chat/sessions")
    session_id = resp.json()["id"]
    await client.post(f"/api/v1/chat/sessions/{session_id}/messages", json={"text": "Hi"})

    resp = await client.get(f"/api/v1/chat/sessions/{session_id}/messages")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2  # customer + assistant turn


@pytest.mark.asyncio
async def test_escalate_session_endpoint(client):
    resp = await client.post("/api/v1/chat/sessions")
    session_id = resp.json()["id"]

    resp = await client.post(f"/api/v1/chat/sessions/{session_id}/escalate", json={"reason": "test escalation"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["escalated"] is True
    assert body["reply"]


@pytest.mark.asyncio
async def test_unknown_query_escalates_gracefully(client):
    resp = await client.post("/api/v1/chat/sessions")
    session_id = resp.json()["id"]
    resp = await client.post(
        f"/api/v1/chat/sessions/{session_id}/messages", json={"text": "Do you sell laptops for gaming?"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["intent"] == "UNKNOWN"
    assert body["escalated"] is True


@pytest.mark.asyncio
async def test_order_status_query_escalates_gracefully(client):
    resp = await client.post("/api/v1/chat/sessions")
    session_id = resp.json()["id"]
    resp = await client.post(f"/api/v1/chat/sessions/{session_id}/messages", json={"text": "Where is my order?"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["intent"] == "ORDER_STATUS"
    assert body["escalated"] is True
    assert "logged in" in body["reply"]


@pytest.mark.asyncio
async def test_message_to_unknown_session_returns_404(client):
    import uuid

    resp = await client.post(f"/api/v1/chat/sessions/{uuid.uuid4()}/messages", json={"text": "Hi"})
    assert resp.status_code == 404
