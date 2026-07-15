"""SQLAlchemy bindings for the Postgres ENUM types defined in docs/schema.sql.

`create_type=False` on every one: the enum types are created by the Alembic migration's raw
`op.execute(schema.sql)` (see alembic/versions), not by SQLAlchemy's `create_all`/autogenerate.
"""
from __future__ import annotations

from sqlalchemy.dialects.postgresql import ENUM as PGEnum

order_status_enum = PGEnum(
    "pending", "confirmed", "packed", "shipped", "delivered", "cancelled",
    name="order_status", create_type=False,
)
payment_method_enum = PGEnum(
    "upi", "credit_card", "debit_card", "cod", name="payment_method", create_type=False,
)
payment_status_enum = PGEnum(
    "pending", "authorized", "captured", "failed", "refunded", name="payment_status", create_type=False,
)
discount_type_enum = PGEnum("percent", "flat", name="discount_type", create_type=False)
chat_sender_enum = PGEnum(
    "customer", "assistant", "system", "human_agent", name="chat_sender", create_type=False,
)
adjustment_reason_enum = PGEnum(
    "recount", "damage", "return_to_stock", "correction", "other",
    name="adjustment_reason", create_type=False,
)
