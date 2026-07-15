# StationIQ — Database Schema

**Engine:** PostgreSQL 16 · **Normal form:** 3NF · **Canonical DDL:** [schema.sql](schema.sql)

## 1. Design Notes

- `users` is the single authentication table (email + password hash + role). `customers` and
  `employees` are 1:1 profile extensions — a row only exists in one of them per user, chosen by
  `role_id`. This avoids duplicating auth logic per role while keeping customer-only and
  staff-only fields out of a bloated shared table.
- `products.specifications` uses `JSONB` for the open-ended spec bag (ruling, size, page count,
  etc. differ per category) while everything queried/filtered/sorted (price, category, brand,
  stock) stays as typed relational columns with indexes — JSONB is not used for anything the
  catalog listing needs to filter on.
- `inventory` is 1:1 with `products` (single-store Phase 1, see [02-architecture.md §5](02-architecture.md)).
  `quantity_reserved` supports the checkout reservation flow (§3.1 of the architecture doc) so
  concurrent checkouts can't both sell the last unit.
- `order_items` snapshots `product_name_snapshot`/`sku_snapshot`/`unit_price` so historical orders
  stay accurate even if a product is later renamed or repriced — a classic normalization exception
  that is intentional (order history is a point-in-time record, not a live join).
- `order_status_history` gives order tracking (FR-1.7) an append-only audit trail distinct from
  general `audit_logs`, which covers admin/security-relevant actions across all entities.
- `chat_sessions.customer_id` is nullable to support anonymous/guest chatbot usage on the storefront.
- `settings` is a generic key/value table (JSONB value) rather than a rigid singleton row, so new
  store-info fields (e.g., holiday hours, new payment method) don't require a migration.
- All primary keys are `UUID` except low-cardinality lookup tables (`roles`, `permissions`,
  `brands`, `categories`, `coupons`) which use `SERIAL`/`SMALLSERIAL` — cheaper joins for reference
  data that's never sharded or merged across environments.

## 2. Table Inventory

| Table | Purpose |
|---|---|
| `roles`, `permissions`, `role_permissions` | RBAC definition |
| `users`, `refresh_tokens` | Authentication |
| `customers`, `employees` | Role-specific profiles |
| `addresses` | Customer shipping/billing addresses |
| `brands`, `categories`, `products`, `product_images`, `reviews`, `wishlist_items` | Catalog |
| `inventory`, `stock_adjustments`, `purchase_entries` | Inventory management |
| `coupons` | Discounts |
| `orders`, `order_items`, `order_status_history` | Order management |
| `payments` | Payment records |
| `chat_sessions`, `chat_messages` | AI chatbot |
| `settings` | Store configuration |
| `audit_logs` | Security/change audit trail |

## 3. Entity-Relationship Diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : "has"
    ROLES ||--o{ ROLE_PERMISSIONS : "grants"
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : "granted via"
    USERS ||--o| CUSTOMERS : "is a"
    USERS ||--o| EMPLOYEES : "is a"
    USERS ||--o{ REFRESH_TOKENS : "owns"
    CUSTOMERS ||--o{ ADDRESSES : "has"
    CUSTOMERS ||--o{ ORDERS : "places"
    CUSTOMERS ||--o{ REVIEWS : "writes"
    CUSTOMERS ||--o{ WISHLIST_ITEMS : "saves"
    CUSTOMERS ||--o{ CHAT_SESSIONS : "starts"

    CATEGORIES ||--o{ CATEGORIES : "parent of"
    CATEGORIES ||--o{ PRODUCTS : "classifies"
    BRANDS ||--o{ PRODUCTS : "makes"
    PRODUCTS ||--o{ PRODUCT_IMAGES : "has"
    PRODUCTS ||--o{ REVIEWS : "receives"
    PRODUCTS ||--o{ WISHLIST_ITEMS : "saved as"
    PRODUCTS ||--|| INVENTORY : "stocked as"
    PRODUCTS ||--o{ STOCK_ADJUSTMENTS : "adjusted"
    PRODUCTS ||--o{ PURCHASE_ENTRIES : "restocked"
    PRODUCTS ||--o{ ORDER_ITEMS : "ordered as"

    ORDERS ||--o{ ORDER_ITEMS : "contains"
    ORDERS ||--o{ ORDER_STATUS_HISTORY : "tracked by"
    ORDERS ||--o{ PAYMENTS : "paid by"
    ORDERS }o--|| ADDRESSES : "ships to"
    ORDERS }o--o| COUPONS : "discounted by"

    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : "contains"

    USERS ||--o{ AUDIT_LOGS : "performs"
```

## 4. Indexing Strategy

| Table | Index | Reason |
|---|---|---|
| `products` | GIN trigram on `name` | Fast `ILIKE`/fuzzy product-name search (chatbot + catalog search) |
| `products` | btree on `category_id`, `brand_id`, `price` | Catalog filter/sort |
| `products` | partial index `WHERE is_active` | Storefront never queries inactive products |
| `inventory` | partial index `WHERE quantity_available <= reorder_threshold` | O(1)-ish low-stock alert query for the admin dashboard |
| `orders` | `customer_id`, `status`, `placed_at DESC` | Order history, admin order list/filter, dashboard "recent orders" |
| `chat_messages` | `session_id` | Conversation history load per session |
| `audit_logs` | `(entity_type, entity_id)` | "show history for this record" admin lookups |

## 5. Migration Strategy

Alembic manages schema evolution in the real backend (`backend/alembic/versions/`). `schema.sql` is
the human-reviewable source of truth this PRD/architecture set references; the first Alembic
revision is generated from it (`alembic revision --autogenerate` against the SQLAlchemy models,
diffed against this file to confirm parity) — see [07-folder-structures.md](07-folder-structures.md).
