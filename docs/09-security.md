# StationIQ — Security Best Practices

## 1. Authentication

- Passwords hashed with `bcrypt` (via `passlib`), cost factor ≥ 12. Never logged, never returned
  in any response.
- JWT access tokens: 15-minute expiry, signed HS256 (or RS256 if multi-service verification is
  needed later), contain `sub` (user id), `role`, `exp`, `iat`, `jti`.
- Refresh tokens: 7-day expiry, stored **hashed** in `refresh_tokens` (never store the raw token),
  rotated on every use (old token revoked, new one issued) — detects token replay/theft.
- Logout revokes the refresh token (`revoked_at` set); all-device logout revokes every token row
  for that `user_id`.
- Password reset uses a single-use, short-expiry (15 min) signed token emailed to the account —
  never reveals whether an email exists (`200 OK` regardless, actual email sent only if it does).

## 2. Authorization (RBAC)

Every protected endpoint declares its minimum role via a FastAPI dependency
(`require_role(Role.MANAGER)`), checked against the JWT's `role` claim after signature/expiry
validation. Ownership checks (e.g., a Customer can only see their own orders) are enforced in the
use case layer, not just the router, so a bug in one endpoint can't leak another customer's data.

| Capability | Customer | Employee | Manager | Administrator |
|---|:---:|:---:|:---:|:---:|
| Browse/search catalog, use chatbot | ✅ | ✅ | ✅ | ✅ |
| Manage own profile/addresses/wishlist | ✅ | — | — | — |
| Place/cancel own orders | ✅ | — | — | — |
| View any customer's orders | — | ✅ | ✅ | ✅ |
| Update order status | — | ✅ | ✅ | ✅ |
| Adjust stock / purchase entries | — | — | ✅ | ✅ |
| Create/edit products, categories, brands | — | — | ✅ | ✅ |
| Delete products | — | — | — | ✅ |
| View reports | — | — | ✅ | ✅ |
| Deactivate customer accounts | — | — | — | ✅ |
| Manage users/roles/settings | — | — | — | ✅ |
| View audit logs | — | — | — | ✅ |

Backed by `roles`/`permissions`/`role_permissions` (see [03-database-schema.md](03-database-schema.md))
so fine-grained permission codes (e.g. `product.delete`) can be reassigned across roles later
without a schema change.

## 3. Input Validation & Injection Prevention

- Every request body validated by Pydantic models at the API boundary — unknown fields rejected
  (`extra="forbid"`), types/ranges enforced (e.g., `quantity: int = Field(gt=0)`).
- All DB access via SQLAlchemy parameterized queries/ORM — no raw string-interpolated SQL. Any
  necessary raw SQL (e.g., trigram search tuning) uses bound parameters only.
- File uploads (product images): validated content-type + magic-byte sniffing (not trusted from the
  filename/header alone), size-limited, re-encoded before storage, stored under a randomized S3 key
  (not the original filename) to prevent path traversal / overwrite.
- Output encoding: React/Next.js escapes by default; any `dangerouslySetInnerHTML` use is
  explicitly disallowed for user-generated content (reviews, chat messages).

## 4. OWASP Top 10 — Mitigation Summary

| Risk | Mitigation |
|---|---|
| Broken Access Control | RBAC at router + use-case layer; ownership checks on all "my data" endpoints; deny-by-default on new routes |
| Cryptographic Failures | bcrypt for passwords, TLS everywhere in transit, encrypted DB volume at rest in prod, secrets never in source |
| Injection | Parameterized queries only, Pydantic validation, no raw SQL string concatenation |
| Insecure Design | Threat-modeled checkout/payment flow (stock reservation, idempotency keys), rate limits on auth endpoints |
| Security Misconfiguration | No debug mode in prod, restrictive CORS allow-list, security headers via NGINX (`X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`) |
| Vulnerable/Outdated Components | Dependabot/`pip-audit`/`npm audit` in CI, pinned versions, monthly patch review |
| Identification & Auth Failures | Short-lived access tokens, rotated refresh tokens, bcrypt, account lockout after repeated failed logins |
| Software & Data Integrity | CI-built, signed/tagged images only; no arbitrary `curl \| sh` in Dockerfiles; Alembic migrations reviewed in PR |
| Logging & Monitoring Failures | Structured logs with request-id correlation, audit log for security-relevant actions, alerting on error-rate spikes |
| SSRF | Payment webhook/gateway calls go through an allow-listed adapter, no user-controlled outbound URL fetches |

## 5. Rate Limiting & Abuse Prevention

- Redis-backed rate limiting on `/auth/login` (e.g., 5 attempts / 15 min / IP+email pair) and
  `/auth/register` to blunt credential stuffing and account-creation abuse.
- Chatbot endpoint rate-limited per session to prevent scripted flooding of DB-lookup queries.
- `Idempotency-Key` required on `POST /orders` and `POST /payments/*` to prevent duplicate charges
  on client retry (see [04-api-specification.md §14](04-api-specification.md)).

## 6. Secrets Management

- No secrets in source control; `.env` files gitignored, `.env.example` documents required keys
  with placeholder values only.
- Production secrets injected via the host's secret manager (e.g., Docker/K8s secrets, cloud
  secret manager) as environment variables at container start — never baked into images.
- `JWT_SECRET_KEY` and DB/S3 credentials rotated on a defined schedule and immediately on suspected
  compromise; refresh-token rotation limits blast radius of a leaked token.

## 7. Audit Logging

Security- and business-relevant mutations (role changes, price changes, order cancellations,
account deactivation, settings updates) publish a domain event consumed by the `audit` module,
writing an immutable `audit_logs` row (actor, action, entity, before/after, IP, timestamp) — see
[03-database-schema.md](03-database-schema.md). Audit logs are append-only (no update/delete API).

## 8. Data Privacy

- PII (name, email, phone, addresses) scoped to `customers`/`addresses`; access restricted to the
  owning customer plus Employee/Manager/Administrator roles (for support purposes), all reads
  auditable.
- Account deactivation (FR-3.5) retains order history for accounting/legal purposes but blocks
  login and removes the account from customer-search default results.
