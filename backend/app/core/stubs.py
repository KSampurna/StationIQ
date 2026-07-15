"""Shared helper for stubbed (Phase-2) endpoints.

Per the task scope: stubbed endpoints keep the real route path/method (so the full URL surface in
docs/04-api-specification.md exists and extending it later is additive) but return `501` with
`{"error": {"code": "NOT_IMPLEMENTED", "message": ..., "details": {"seeAlso": "docs/..."}}}`.
"""
from __future__ import annotations

from app.core.exceptions import NotImplementedApiError


def not_implemented(message: str, see_also: str) -> NotImplementedApiError:
    return NotImplementedApiError(message, details={"seeAlso": see_also}, code="NOT_IMPLEMENTED")
