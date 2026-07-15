# StationIQ — UI/UX Wireframes (Phase 1)

**Design language:** modern, clean retail UI. Rounded cards, generous whitespace, single accent
color for CTAs, full light/dark theme parity (`prefers-color-scheme` + manual toggle). All screens
specified at three breakpoints: mobile (375px), tablet (768px), desktop (1280px+).

An interactive HTML mockup of the key screens (home, product listing, cart, chat widget, admin
dashboard) is provided alongside this doc as a companion Artifact.

---

## 1. Customer — Landing Page (`/`)

**Desktop:** sticky top nav (logo, search bar, cart icon, account icon) → hero banner (carousel,
CTA button) → category tile grid (6–8 tiles) → "Featured Products" carousel → "Best Sellers" grid →
"New Arrivals" grid → "Today's Offers" banner strip → footer (links, store info). AI chat widget:
floating circular button, bottom-right, expands to a 380×560px panel.

**Tablet:** nav collapses search into an icon-triggered overlay; category grid drops to 4 columns;
carousels remain horizontally scrollable.

**Mobile:** hamburger nav; search bar is a full-width bar under the logo; category tiles become a
horizontally-scrollable row; all "grid" sections become horizontally-scrollable carousels or 2-col
grids; chat widget button shrinks to 48px, panel becomes full-screen on open.

## 2. Product Listing (`/products`)

Desktop: left sidebar filters (category tree, brand checkboxes, price range slider, availability
toggle) + right content area (sort dropdown, results count, 4-column product card grid, pagination).
Tablet: sidebar becomes a collapsible drawer triggered by a "Filters" button; grid drops to 3 cols.
Mobile: filters open as a bottom sheet; grid is 2 columns; sort is a dropdown above the grid.

Product card: image, name, brand, rating stars + review count, price (strikethrough original +
discounted price when `discountPercent > 0`), availability badge (In Stock / Low Stock / Out of
Stock), quick "Add to Cart" button, wishlist heart icon.

## 3. Product Details (`/products/[slug]`)

Desktop: two-column — left: image gallery (main + thumbnails); right: name, brand, rating, price
block, stock badge, quantity stepper, "Add to Cart" + "Buy Now", short description, specifications
table, delivery estimate. Below: tabs (Description | Specifications | Reviews) then a "Related
Products" carousel. Tablet/mobile: stacks to single column, image gallery becomes a swipeable
carousel, tabs become accordions.

## 4. Shopping Cart (`/cart`)

Desktop: two-column — left: line items (image, name, unit price, quantity stepper, remove button,
line total) stacked as rows; right: sticky order summary card (subtotal, discount, coupon input +
apply button, tax, total, "Proceed to Checkout" button). Empty state: illustration + "Browse
Products" CTA. Mobile/tablet: order summary card moves below the line items and becomes a collapsible
sticky footer bar showing total + checkout button.

## 5. Checkout (`/checkout`)

Multi-step (desktop: horizontal stepper; mobile: numbered accordion): **1. Contact & Address**
(select saved address or add new; shipping + billing, "same as shipping" checkbox) → **2. Delivery
Option** (standard/express radio cards) → **3. Payment Method** (UPI / Credit Card / Debit Card / COD
radio cards, method-specific fields shown conditionally) → **4. Review & Place Order** (summary of
all above + final total + "Place Order"). Order confirmation screen shows order number + tracking
CTA.

## 6. Order Tracking (`/orders/[id]`)

Horizontal stepper (desktop) / vertical timeline (mobile) with 6 nodes: Pending → Confirmed →
Packed → Shipped → Delivered, with Cancelled shown as a red terminal state replacing the remaining
nodes if applicable. Below: order items list, shipping address, payment summary, "Download Invoice"
and "Cancel Order" (conditional on state) buttons.

## 7. Customer Dashboard (`/account`)

Left nav (desktop) / top tab bar (mobile): Profile · Saved Addresses · Order History · Wishlist.
Profile: editable form. Order History: table/list of past orders with status badge + "View" link.
Wishlist: product-card grid with "Move to Cart" / remove actions.

## 8. Login / Registration (`/login`, `/register`)

Centered card (max-width 420px) on a subtle branded background, works identically at all
breakpoints. Login: email + password, "Forgot password?" link, "Create an account" link. Registration:
name, email, phone, password + confirm, terms checkbox. Both support inline field-level validation
errors.

## 9. Admin — Dashboard (`/admin`)

Left sidebar nav (collapsible on tablet, off-canvas on mobile): Dashboard, Products, Inventory,
Orders, Customers, Reports, Settings. Top bar: search, notifications, user menu (incl. theme
toggle). Main area: stat-tile row (Today's Sales, Monthly Sales, Pending Orders, Low Stock Count),
revenue trend chart, two side-by-side panels (Recent Orders table, Popular Products list),
inventory-alerts panel.

## 10. Admin — Inventory / Orders / Customers / Reports

- **Inventory** (`/admin/inventory`): data table (product, SKU, available qty, reserved, reorder
  threshold, status badge), row actions (Adjust Stock, View History), "Record Purchase Entry" button
  opens a modal/drawer form. Low-stock rows highlighted.
- **Orders** (`/admin/orders`): filterable/sortable data table (order #, customer, date, status,
  total), row click → detail drawer with items, status-update dropdown (only legal transitions
  shown), "Generate Invoice" and "Cancel" actions.
- **Customers** (`/admin/customers`): searchable data table (name, email, phone, orders count,
  status), row click → detail view with purchase history tab; "Deactivate/Reactivate" toggle.
- **Reports** (`/admin/reports`): tab bar (Sales | Inventory | Revenue | Customer | Orders), each
  tab: date-range picker, chart + data table, "Export CSV" button.

All admin data tables: responsive via horizontal scroll on tablet/mobile rather than reflow (data
density is a deliberate admin-UX trade-off vs. the customer app).

## 11. AI Chat Window

Header: assistant avatar/name + minimize/close. Message list: customer messages right-aligned
(accent color), assistant messages left-aligned (neutral surface), inline product-card mini-results
rendered directly in the message stream for `PRODUCT_SEARCH`/`STOCK_CHECK` replies, quick-reply chips
for `suggestedActions`. Footer: text input + send button, "Talk to a human" link always visible.
Escalated state: banner "You're now connected with our support team" replaces the input placeholder.

## 12. Theming

CSS custom properties for both palettes; `data-theme="light"|"dark"` on `<html>`, respected in both
customer and admin apps. Accent, surface, border, and status colors (in-stock/low-stock/out-of-stock,
order-status colors) are tokens, not hardcoded hex, so a future rebrand or white-label is a token
change, not a component rewrite.
