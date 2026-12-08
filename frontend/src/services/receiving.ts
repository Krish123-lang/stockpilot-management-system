import { apiClient } from "../lib/apiClient";
import type { Paginated } from "../types/catalog";
import type { GoodsReceivedNote, GRNPayload } from "../types/receiving";

export const receivingService = {
  list: async (): Promise<Paginated<GoodsReceivedNote>> => {
    const { data } = await apiClient.get<Paginated<GoodsReceivedNote>>(
      "/api/v1/goods-received-notes"
    );
    return data;
  },
  create: (payload: GRNPayload) =>
    apiClient.post("/api/v1/goods-received-notes", payload),
};
