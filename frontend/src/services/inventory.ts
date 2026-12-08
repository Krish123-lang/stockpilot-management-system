import { apiClient } from "../lib/apiClient";
import type {
  AdjustmentPayload,
  InventoryBalance,
  StockActionPayload,
  StockMovement,
  TransferPayload,
} from "../types/inventory";
import type { Paginated } from "../types/catalog";

export const inventoryService = {
  balances: async (): Promise<Paginated<InventoryBalance>> => {
    const { data } = await apiClient.get<Paginated<InventoryBalance>>(
      "/api/v1/inventory"
    );
    return data;
  },
  movements: async (): Promise<Paginated<StockMovement>> => {
    const { data } = await apiClient.get<Paginated<StockMovement>>(
      "/api/v1/inventory/movements"
    );
    return data;
  },
  receive: (payload: StockActionPayload) =>
    apiClient.post("/api/v1/inventory/receipts", payload),
  issue: (payload: StockActionPayload) =>
    apiClient.post("/api/v1/inventory/issues", payload),
  adjust: (payload: AdjustmentPayload) =>
    apiClient.post("/api/v1/inventory/adjust", payload),
  transfer: (payload: TransferPayload) =>
    apiClient.post("/api/v1/inventory/transfer", payload),
};
