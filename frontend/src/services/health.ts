import { apiClient } from "../lib/apiClient";

export interface HealthResponse {
  status: "ok" | "ready" | "error";
  detail?: string;
}

export async function getReadiness(): Promise<HealthResponse> {
  const { data } = await apiClient.get<HealthResponse>("/health/ready");
  return data;
}
