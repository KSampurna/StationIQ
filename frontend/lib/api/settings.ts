import { apiFetch } from "@/lib/api/client";
import type { StoreInfo } from "@/lib/types";

export function getStoreInfo(): Promise<StoreInfo> {
  return apiFetch<StoreInfo>("/settings/store-info");
}
