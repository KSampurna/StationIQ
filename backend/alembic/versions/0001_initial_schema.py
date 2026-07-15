"""Initial schema — executes docs/schema.sql verbatim.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-07-15

This migration intentionally does NOT use SQLAlchemy's autogenerate/op.create_table calls. Per
docs/03-database-schema.md §5: "schema.sql is the human-reviewable source of truth... the first
Alembic revision is generated from it." Executing the canonical DDL directly guarantees byte-for-byte
parity with the reviewed schema (column types, constraints, indexes, enums) instead of risking drift
from a hand- or tool-generated equivalent.
"""
from __future__ import annotations

from typing import Sequence, Union

from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SCHEMA_SQL = r"""
-- ============================================================================
-- StationIQ — PostgreSQL Schema (Phase 1)
-- Normalized to 3NF. Run via Alembic migrations in the real backend;
-- this file is the canonical reference DDL for docs/03-database-schema.md.
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "pg_trgm";    -- fuzzy/ILIKE product search
CREATE EXTENSION IF NOT EXISTS "citext";     -- case-insensitive email

-- ----------------------------------------------------------------------------
-- ENUM TYPES
-- ----------------------------------------------------------------------------
CREATE TYPE order_status AS ENUM ('pending','confirmed','packed','shipped','delivered','cancelled');
CREATE TYPE payment_method AS ENUM ('upi','credit_card','debit_card','cod');
CREATE TYPE payment_status AS ENUM ('pending','authorized','captured','failed','refunded');
CREATE TYPE discount_type AS ENUM ('percent','flat');
CREATE TYPE chat_sender AS ENUM ('customer','assistant','system','human_agent');
CREATE TYPE adjustment_reason AS ENUM ('recount','damage','return_to_stock','correction','other');

-- ----------------------------------------------------------------------------
-- IDENTITY & ACCESS
-- ----------------------------------------------------------------------------
CREATE TABLE roles (
    id              SMALLSERIAL PRIMARY KEY,
    name            VARCHAR(50) NOT NULL UNIQUE,   -- customer | employee | manager | administrator
    description     VARCHAR(255)
);

CREATE TABLE permissions (
    id              SMALLSERIAL PRIMARY KEY,
    code            VARCHAR(100) NOT NULL UNIQUE,  -- e.g. 'product.create', 'order.cancel'
    description     VARCHAR(255)
);

CREATE TABLE role_permissions (
    role_id         SMALLINT NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    permission_id   SMALLINT NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           CITEXT NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role_id         SMALLINT NOT NULL REFERENCES roles(id),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at   TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_users_role_id ON users(role_id);

CREATE TABLE refresh_tokens (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash      VARCHAR(255) NOT NULL UNIQUE,
    expires_at      TIMESTAMPTZ NOT NULL,
    revoked_at      TIMESTAMPTZ,
    user_agent      VARCHAR(255),
    ip_address      INET,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_refresh_tokens_user_id ON refresh_tokens(user_id);

-- ----------------------------------------------------------------------------
-- CUSTOMERS & EMPLOYEES (1:1 extensions of users)
-- ----------------------------------------------------------------------------
CREATE TABLE customers (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    phone           VARCHAR(20),
    date_of_birth   DATE,
    is_deactivated  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE employees (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    employee_code   VARCHAR(30) NOT NULL UNIQUE,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    designation     VARCHAR(100),
    hire_date       DATE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE addresses (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id         UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    label               VARCHAR(50),               -- 'Home', 'Office'
    line1               VARCHAR(255) NOT NULL,
    line2               VARCHAR(255),
    city                VARCHAR(100) NOT NULL,
    state               VARCHAR(100) NOT NULL,
    postal_code         VARCHAR(20) NOT NULL,
    country             VARCHAR(100) NOT NULL DEFAULT 'India',
    is_default_shipping BOOLEAN NOT NULL DEFAULT FALSE,
    is_default_billing  BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_addresses_customer_id ON addresses(customer_id);

-- ----------------------------------------------------------------------------
-- CATALOG
-- ----------------------------------------------------------------------------
CREATE TABLE brands (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    slug        VARCHAR(120) NOT NULL UNIQUE,
    logo_url    VARCHAR(500),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE categories (
    id                  SERIAL PRIMARY KEY,
    name                VARCHAR(100) NOT NULL,
    slug                VARCHAR(120) NOT NULL UNIQUE,
    parent_category_id  INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    description         VARCHAR(500),
    image_url           VARCHAR(500),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_categories_parent_id ON categories(parent_category_id);

CREATE TABLE products (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku                 VARCHAR(64) NOT NULL UNIQUE,
    barcode             VARCHAR(64) UNIQUE,
    name                VARCHAR(255) NOT NULL,
    slug                VARCHAR(280) NOT NULL UNIQUE,
    description         TEXT,
    specifications      JSONB NOT NULL DEFAULT '{}',   -- {"size":"A4","pages":200,"ruling":"single-line"}
    category_id         INTEGER NOT NULL REFERENCES categories(id),
    brand_id            INTEGER REFERENCES brands(id),
    price               NUMERIC(10,2) NOT NULL CHECK (price >= 0),
    discount_percent    NUMERIC(5,2) NOT NULL DEFAULT 0 CHECK (discount_percent BETWEEN 0 AND 100),
    tax_rate            NUMERIC(5,2) NOT NULL DEFAULT 0,
    rating_avg          NUMERIC(3,2) NOT NULL DEFAULT 0,
    review_count        INTEGER NOT NULL DEFAULT 0,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    is_best_seller      BOOLEAN NOT NULL DEFAULT FALSE,
    is_new_arrival      BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_products_brand_id ON products(brand_id);
CREATE INDEX idx_products_name_trgm ON products USING GIN (name gin_trgm_ops);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_products_is_active ON products(is_active) WHERE is_active = TRUE;

CREATE TABLE product_images (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    url             VARCHAR(500) NOT NULL,
    alt_text        VARCHAR(255),
    sort_order      SMALLINT NOT NULL DEFAULT 0,
    is_primary      BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX idx_product_images_product_id ON product_images(product_id);

CREATE TABLE reviews (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    customer_id     UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    rating          SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title           VARCHAR(150),
    comment         TEXT,
    is_approved     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (product_id, customer_id)
);
CREATE INDEX idx_reviews_product_id ON reviews(product_id);

CREATE TABLE wishlist_items (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id     UUID NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    product_id      UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    added_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (customer_id, product_id)
);
CREATE INDEX idx_wishlist_customer_id ON wishlist_items(customer_id);

-- ----------------------------------------------------------------------------
-- INVENTORY
-- ----------------------------------------------------------------------------
CREATE TABLE inventory (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id          UUID NOT NULL UNIQUE REFERENCES products(id) ON DELETE CASCADE,
    quantity_available  INTEGER NOT NULL DEFAULT 0 CHECK (quantity_available >= 0),
    quantity_reserved   INTEGER NOT NULL DEFAULT 0 CHECK (quantity_reserved >= 0),
    reorder_threshold   INTEGER NOT NULL DEFAULT 10,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_inventory_low_stock ON inventory(product_id) WHERE quantity_available <= reorder_threshold;

CREATE TABLE stock_adjustments (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID NOT NULL REFERENCES products(id),
    adjusted_by     UUID REFERENCES users(id),
    quantity_delta  INTEGER NOT NULL,          -- positive or negative
    reason          adjustment_reason NOT NULL,
    note            VARCHAR(255),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_stock_adjustments_product_id ON stock_adjustments(product_id);

CREATE TABLE purchase_entries (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id      UUID NOT NULL REFERENCES products(id),
    supplier_name   VARCHAR(150) NOT NULL,
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_cost       NUMERIC(10,2) NOT NULL CHECK (unit_cost >= 0),
    received_by     UUID REFERENCES users(id),
    received_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_purchase_entries_product_id ON purchase_entries(product_id);

-- ----------------------------------------------------------------------------
-- COUPONS
-- ----------------------------------------------------------------------------
CREATE TABLE coupons (
    id                  SERIAL PRIMARY KEY,
    code                VARCHAR(40) NOT NULL UNIQUE,
    description         VARCHAR(255),
    discount_type       discount_type NOT NULL,
    discount_value      NUMERIC(10,2) NOT NULL CHECK (discount_value >= 0),
    min_order_value     NUMERIC(10,2) NOT NULL DEFAULT 0,
    max_discount_amount NUMERIC(10,2),
    valid_from          TIMESTAMPTZ NOT NULL,
    valid_to            TIMESTAMPTZ NOT NULL,
    usage_limit         INTEGER,
    times_used          INTEGER NOT NULL DEFAULT 0,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (valid_to > valid_from)
);

-- ----------------------------------------------------------------------------
-- ORDERS
-- ----------------------------------------------------------------------------
CREATE TABLE orders (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_number        VARCHAR(30) NOT NULL UNIQUE,   -- human-friendly, e.g. SIQ-2026-000123
    customer_id         UUID NOT NULL REFERENCES customers(id),
    status              order_status NOT NULL DEFAULT 'pending',
    shipping_address_id UUID NOT NULL REFERENCES addresses(id),
    billing_address_id  UUID NOT NULL REFERENCES addresses(id),
    delivery_option     VARCHAR(50) NOT NULL DEFAULT 'standard',
    payment_method      payment_method NOT NULL,
    coupon_id           INTEGER REFERENCES coupons(id),
    subtotal            NUMERIC(10,2) NOT NULL,
    discount_amount     NUMERIC(10,2) NOT NULL DEFAULT 0,
    tax_amount          NUMERIC(10,2) NOT NULL DEFAULT 0,
    shipping_fee        NUMERIC(10,2) NOT NULL DEFAULT 0,
    total_amount        NUMERIC(10,2) NOT NULL,
    placed_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_placed_at ON orders(placed_at DESC);

CREATE TABLE order_items (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id            UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id          UUID NOT NULL REFERENCES products(id),
    product_name_snapshot VARCHAR(255) NOT NULL,   -- denormalized snapshot at purchase time
    sku_snapshot        VARCHAR(64) NOT NULL,
    unit_price          NUMERIC(10,2) NOT NULL,
    quantity            INTEGER NOT NULL CHECK (quantity > 0),
    discount_amount     NUMERIC(10,2) NOT NULL DEFAULT 0,
    line_total          NUMERIC(10,2) NOT NULL
);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);

CREATE TABLE order_status_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id        UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    status          order_status NOT NULL,
    changed_by      UUID REFERENCES users(id),
    note            VARCHAR(255),
    changed_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_order_status_history_order_id ON order_status_history(order_id);

-- ----------------------------------------------------------------------------
-- PAYMENTS
-- ----------------------------------------------------------------------------
CREATE TABLE payments (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id            UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    method              payment_method NOT NULL,
    provider_reference  VARCHAR(255),          -- gateway transaction id (null for COD until settled)
    amount              NUMERIC(10,2) NOT NULL,
    currency            VARCHAR(3) NOT NULL DEFAULT 'INR',
    status              payment_status NOT NULL DEFAULT 'pending',
    paid_at             TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_payments_order_id ON payments(order_id);

-- ----------------------------------------------------------------------------
-- AI CHATBOT
-- ----------------------------------------------------------------------------
CREATE TABLE chat_sessions (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id         UUID REFERENCES customers(id),   -- NULL for anonymous/guest chat
    started_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    ended_at            TIMESTAMPTZ,
    escalated_to_human  BOOLEAN NOT NULL DEFAULT FALSE,
    escalation_reason   VARCHAR(255)
);
CREATE INDEX idx_chat_sessions_customer_id ON chat_sessions(customer_id);

CREATE TABLE chat_messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id      UUID NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    sender          chat_sender NOT NULL,
    message_text    TEXT NOT NULL,
    intent          VARCHAR(60),               -- e.g. 'PRODUCT_SEARCH', 'ORDER_STATUS'
    entities        JSONB NOT NULL DEFAULT '{}',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_chat_messages_session_id ON chat_messages(session_id);

-- ----------------------------------------------------------------------------
-- SETTINGS & AUDIT
-- ----------------------------------------------------------------------------
CREATE TABLE settings (
    key             VARCHAR(100) PRIMARY KEY,   -- 'store_name','store_timings','accepted_payment_methods'...
    value           JSONB NOT NULL,
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE audit_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES users(id),
    action          VARCHAR(100) NOT NULL,      -- 'product.update','order.cancel','user.role_change'
    entity_type     VARCHAR(60) NOT NULL,
    entity_id       VARCHAR(60) NOT NULL,
    old_value       JSONB,
    new_value       JSONB,
    ip_address      INET,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);

-- ----------------------------------------------------------------------------
-- SEED: base roles + permissions (minimal, expand per 09-security.md RBAC matrix)
-- ----------------------------------------------------------------------------
INSERT INTO roles (name, description) VALUES
    ('customer', 'Storefront shopper'),
    ('employee', 'Front-line shop staff'),
    ('manager', 'Store-level manager'),
    ('administrator', 'Full platform access');

"""

# Reverse-order DROP statements for `alembic downgrade -1` (docs/10-testing-strategy.md §3:
# "alembic upgrade head then alembic downgrade -1 runs clean on a fresh DB").
DOWNGRADE_SQL = """
DROP TABLE IF EXISTS audit_logs CASCADE;
DROP TABLE IF EXISTS chat_messages CASCADE;
DROP TABLE IF EXISTS chat_sessions CASCADE;
DROP TABLE IF EXISTS settings CASCADE;
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS order_status_history CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS coupons CASCADE;
DROP TABLE IF EXISTS purchase_entries CASCADE;
DROP TABLE IF EXISTS stock_adjustments CASCADE;
DROP TABLE IF EXISTS inventory CASCADE;
DROP TABLE IF EXISTS wishlist_items CASCADE;
DROP TABLE IF EXISTS reviews CASCADE;
DROP TABLE IF EXISTS product_images CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS brands CASCADE;
DROP TABLE IF EXISTS addresses CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS refresh_tokens CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS role_permissions CASCADE;
DROP TABLE IF EXISTS permissions CASCADE;
DROP TABLE IF EXISTS roles CASCADE;

DROP TYPE IF EXISTS adjustment_reason;
DROP TYPE IF EXISTS chat_sender;
DROP TYPE IF EXISTS discount_type;
DROP TYPE IF EXISTS payment_status;
DROP TYPE IF EXISTS payment_method;
DROP TYPE IF EXISTS order_status;
"""


def _execute_statements(sql: str) -> None:
    """Strip `--` line comments, then run each `;`-terminated statement as its own
    exec_driver_sql call.

    Two asyncpg quirks rule out simpler options here: (1) `op.execute()`/`text()` parses literal
    `:identifier` sequences as bind parameters, which misfires on the `"pages":200` example inside
    the products.specifications comment; (2) asyncpg prepares statements individually and refuses
    a string containing multiple commands ("cannot insert multiple commands into a prepared
    statement"), so the whole script can't be sent in one exec_driver_sql call either. Comments are
    stripped first because some of them (e.g. "Run via Alembic migrations in the real backend;")
    contain a literal semicolon that would otherwise split a statement mid-comment. schema.sql has
    no `--` or `;` inside actual string literals (verified), so this text-level approach is safe.
    """
    bind = op.get_bind()
    without_comments = "\n".join(
        line.split("--", 1)[0] for line in sql.splitlines()
    )
    for statement in without_comments.split(";"):
        statement = statement.strip()
        if statement:
            bind.exec_driver_sql(statement)


def upgrade() -> None:
    _execute_statements(SCHEMA_SQL)


def downgrade() -> None:
    _execute_statements(DOWNGRADE_SQL)
