import type { ApiError } from "@/lib/api/client";
import { Button } from "@/components/ui/Button";

/**
 * Shared error/empty state renderer. Since the backend is not guaranteed to be
 * running in this slice, `NETWORK_ERROR` gets a friendlier message than a raw
 * fetch failure so the UI never looks broken/crashed.
 */
export function ErrorState({
  error,
  onRetry,
  title,
}: {
  error: ApiError;
  onRetry?: () => void;
  title?: string;
}) {
  const isNetwork = error.code === "NETWORK_ERROR";
  return (
    <div className="card flex flex-col items-center gap-3 px-6 py-10 text-center">
      <div className="text-2xl" aria-hidden="true">
        {isNetwork ? "📡" : "⚠️"}
      </div>
      <p className="font-display text-base">
        {title ?? (isNetwork ? "Can't reach the server" : "Something went wrong")}
      </p>
      <p className="max-w-sm text-sm text-[var(--ink-soft)]">
        {isNetwork
          ? "The StationIQ backend isn't reachable right now. Once it's running, this page will load automatically."
          : error.message}
      </p>
      {onRetry && (
        <Button variant="ghost" onClick={onRetry}>
          Try again
        </Button>
      )}
    </div>
  );
}
