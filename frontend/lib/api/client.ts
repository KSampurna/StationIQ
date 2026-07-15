import type { ApiErrorBody } from "@/lib/types";
import { getOrCreateGuestCartId } from "@/lib/utils/guestCart";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

/**
 * Typed error thrown by `apiFetch` whenever the backend responds with the
 * `{"error": {code, message, details}}` envelope (docs/04-api-specification.md),
 * or whenever the network/backend is unreachable (e.g. backend not running yet).
 * Components branch on `.code` — `"NETWORK_ERROR"` is a client-side synthetic code
 * for fetch failures so callers can render a consistent "can't reach the server" state.
 */
export class ApiError extends Error {
  code: string;
  details?: Record<string, unknown>;
  status?: number;

  constructor(body: ApiErrorBody, status?: number) {
    super(body.message);
    this.name = "ApiError";
    this.code = body.code;
    this.details = body.details;
    this.status = status;
  }
}

export interface ApiFetchOptions extends RequestInit {
  /** Attach the X-Guest-Cart-Id header (cart endpoints, unauthenticated). */
  withGuestCart?: boolean;
  /** Query params to append (undefined/null values are skipped). */
  query?: Record<string, string | number | boolean | undefined | null>;
}

function buildUrl(path: string, query?: ApiFetchOptions["query"]): string {
  const url = new URL(
    path.startsWith("http") ? path : `${API_BASE_URL}${path}`,
  );
  if (query) {
    for (const [key, value] of Object.entries(query)) {
      if (value === undefined || value === null || value === "") continue;
      url.searchParams.set(key, String(value));
    }
  }
  return url.toString();
}

/**
 * Fetch wrapper: resolves base URL from env, handles JSON encode/decode, attaches
 * X-Guest-Cart-Id where requested, and throws a typed ApiError for both backend
 * error envelopes and network failures so callers can branch on `.code`.
 *
 * // TODO(auth): once JWT auth ships (docs/02-architecture.md §5), this is where the
 * // Authorization header gets attached and a single silent-refresh-then-retry-once
 * // on 401 gets plugged in (per docs/10-testing-strategy.md §5). Skipped in this slice
 * // because there is no auth session yet — storefront reads are public, cart uses the
 * // guest header instead.
 */
export async function apiFetch<T>(
  path: string,
  options: ApiFetchOptions = {},
): Promise<T> {
  const { withGuestCart, query, headers, ...rest } = options;

  const finalHeaders = new Headers(headers);
  if (rest.body && !finalHeaders.has("Content-Type")) {
    finalHeaders.set("Content-Type", "application/json");
  }
  if (withGuestCart) {
    const guestId = getOrCreateGuestCartId();
    if (guestId) finalHeaders.set("X-Guest-Cart-Id", guestId);
  }

  const url = buildUrl(path, query);

  let response: Response;
  try {
    response = await fetch(url, { ...rest, headers: finalHeaders });
  } catch (cause) {
    throw new ApiError(
      {
        code: "NETWORK_ERROR",
        message:
          "Couldn't reach the StationIQ server. It may be starting up or offline.",
        details: { cause: String(cause) },
      },
      undefined,
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const isJson = response.headers.get("content-type")?.includes("application/json");
  const payload = isJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    if (payload && typeof payload === "object" && "error" in payload) {
      throw new ApiError((payload as { error: ApiErrorBody }).error, response.status);
    }
    throw new ApiError(
      {
        code: `HTTP_${response.status}`,
        message: response.statusText || "Request failed",
      },
      response.status,
    );
  }

  return payload as T;
}
