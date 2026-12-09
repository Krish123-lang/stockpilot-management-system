import { apiClient } from "../lib/apiClient";
import type { DashboardData, DashboardFilters } from "../types/dashboard";

export interface ReportResult {
  report: string;
  count: number;
  results: Array<Record<string, string | number>>;
}

export const reportService = {
  list: async (): Promise<string[]> => {
    const { data } = await apiClient.get<string[]>("/api/v1/reports");
    return data;
  },
  view: async (report: string): Promise<ReportResult> => {
    const { data } = await apiClient.get<ReportResult>("/api/v1/reports/view", {
      params: { report },
    });
    return data;
  },
  dashboard: async (filters: DashboardFilters): Promise<DashboardData> => {
    const { data } = await apiClient.get<DashboardData>("/api/v1/reports/dashboard", {
      params: filters,
    });
    return data;
  },
  downloadUrl: (report: string, format: "csv" | "xlsx" | "pdf") =>
    `/api/v1/reports/view?report=${encodeURIComponent(report)}&export=${format}`,
  download: async (report: string, format: "csv" | "xlsx" | "pdf") => {
    const { data } = await apiClient.get<Blob>(reportService.downloadUrl(report, format), {
      responseType: "blob",
    });
    const url = URL.createObjectURL(data);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${report}.${format}`;
    link.click();
    URL.revokeObjectURL(url);
  },
};
