"""Base Pydantic model that serializes to camelCase JSON (docs/04-api-specification.md field examples:
`effectivePrice`, `availabilityStatus`, `discountPercent`, ...) while still accepting snake_case on
input, so Python-side code can use idiomatic snake_case attribute names.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


# Pydantic v2 serializes Decimal to a JSON *string* by default (precision-preserving), but every
# example response body in docs/04-api-specification.md shows money/rating fields as bare JSON
# numbers (e.g. `"price": 95.00`) and the frontend types them as `number`. Use this annotation on
# any DTO field that should round-trip as Decimal in Python but a number on the wire.
DecimalAsNumber = Annotated[Decimal, PlainSerializer(lambda v: float(v), return_type=float, when_used="json")]
