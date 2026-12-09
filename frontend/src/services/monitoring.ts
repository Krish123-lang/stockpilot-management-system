import { apiClient } from "../lib/apiClient";
import type { Paginated } from "../types/catalog";
import type { ReorderSuggestion, StockAlert } from "../types/monitoring";

export const monitoringService = {
  alerts: async (): Promise<StockAlert[]> => {
    const { data } = await apiClient.get<StockAlert[]>("/api/v1/inventory/alerts");
    return data;
  },
  suggestions: async (): Promise<Paginated<ReorderSuggestion>> => {
    const { data } = await apiClient.get<Paginated<ReorderSuggestion>>(
      "/api/v1/inventory/reorder-suggestions"
    );
    return data;
  },
  refresh: () => apiClient.post("/api/v1/inventory/reorder-suggestions/refresh"),
};
