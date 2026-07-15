/**
 * Hand-written TypeScript interfaces mirroring the backend's REST contract
 * (docs/04-api-specification.md). These are hand-maintained for this Phase 1 slice.
 *
 * Long-term source of truth per docs/07-folder-structures.md §4: these should be
 * generated into `shared/openapi-types` from the backend's live `/api/openapi.json`
 * once the backend is scaffolded, and this file becomes a thin re-export.
 */

// ---------------------------------------------------------------------------
// Envelopes
// ---------------------------------------------------------------------------

export interface PaginatedResponse<T> {
  items: T[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface ApiErrorBody {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}

export interface ApiErrorEnvelope {
  error: ApiErrorBody;
}

// ---------------------------------------------------------------------------
// Catalog
// ---------------------------------------------------------------------------

export type AvailabilityStatus = "in_stock" | "low_stock" | "out_of_stock";

export interface Product {
  id: string;
  sku: string;
  name: string;
  slug?: string;
  brand: string;
  category: string;
  price: number;
  discountPercent: number;
  effectivePrice: number;
  rating: number;
  reviewCount: number;
  availableQuantity: number;
  availabilityStatus: AvailabilityStatus;
  primaryImageUrl?: string | null;
  images?: string[];
  description?: string;
  specifications?: Record<string, string | number | boolean>;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  parentId: number | null;
}

export interface Brand {
  id: number;
  name: string;
  slug: string;
}

export interface Review {
  id: string;
  productId: string;
  customerName: string;
  rating: number;
  comment: string;
  createdAt: string;
}

export interface ProductListParams {
  q?: string;
  category?: string;
  brand?: string;
  min_price?: number;
  max_price?: number;
  in_stock?: boolean;
  sort?: "price_asc" | "price_desc" | "newest" | "rating";
  page?: number;
  page_size?: number;
}

// ---------------------------------------------------------------------------
// Cart
// ---------------------------------------------------------------------------

export interface CartItem {
  productId: string;
  name: string;
  sku: string;
  unitPrice: number;
  quantity: number;
  lineTotal: number;
  primaryImageUrl?: string | null;
  availabilityStatus?: AvailabilityStatus;
  availableQuantity?: number;
}

export interface Cart {
  id: string;
  items: CartItem[];
  subtotal: number;
  discountAmount: number;
  couponCode?: string | null;
  taxAmount: number;
  shippingFee: number;
  totalAmount: number;
}

// ---------------------------------------------------------------------------
// Orders
// ---------------------------------------------------------------------------

export type OrderStatus =
  | "pending"
  | "confirmed"
  | "packed"
  | "shipped"
  | "delivered"
  | "cancelled";

export interface OrderItem {
  productId: string;
  name: string;
  quantity: number;
  unitPrice: number;
  lineTotal: number;
}

export interface Order {
  id: string;
  orderNumber: string;
  status: OrderStatus;
  items: OrderItem[];
  subtotal: number;
  discountAmount: number;
  taxAmount: number;
  shippingFee: number;
  totalAmount: number;
  createdAt?: string;
}

// ---------------------------------------------------------------------------
// Chat
// ---------------------------------------------------------------------------

export interface ChatSession {
  id: string;
  escalated?: boolean;
}

export interface ChatProductResult {
  id: string;
  name: string;
  effectivePrice: number;
  availabilityStatus: AvailabilityStatus;
  primaryImageUrl?: string | null;
}

export interface ChatMessage {
  id?: string;
  role: "user" | "assistant";
  text: string;
  createdAt?: string;
  products?: ChatProductResult[];
  suggestedActions?: string[];
}

export interface ChatMessageResponse {
  reply: string;
  intent: string;
  products: ChatProductResult[];
  suggestedActions: string[];
  escalated: boolean;
}

// ---------------------------------------------------------------------------
// Settings
// ---------------------------------------------------------------------------

export interface StoreInfo {
  name: string;
  timings: string;
  contact: string;
  acceptedPaymentMethods: string[];
}

// ---------------------------------------------------------------------------
// Dashboard (admin, stubbed in Phase 1 frontend)
// ---------------------------------------------------------------------------

export interface DashboardSummary {
  todaySales: number;
  monthlySales: number;
  pendingOrders: number;
  lowStockCount: number;
}
