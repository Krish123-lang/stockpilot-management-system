import { apiClient } from "../lib/apiClient";
import type { Paginated } from "../types/catalog";
import type { StockMovement } from "../types/inventory";
import type {
  AuditLog,
  MembershipRecord,
  OrganizationRecord,
  RoleRecord,
} from "../types/admin";

export const adminService = {
  auditLogs: async (): Promise<AuditLog[]> => {
    const { data } = await apiClient.get<Paginated<AuditLog>>("/api/v1/audit-logs");
    return data.results;
  },
  memberships: async (): Promise<MembershipRecord[]> => {
    const { data } = await apiClient.get<MembershipRecord[]>("/api/v1/memberships");
    return data;
  },
  roles: async (): Promise<RoleRecord[]> => {
    const { data } = await apiClient.get<RoleRecord[]>("/api/v1/roles");
    return data;
  },
  updateMembership: (id: string, payload: { role: string; is_active: boolean }) =>
    apiClient.patch(`/api/v1/memberships/${id}`, payload),
  invitations: () => apiClient.get("/api/v1/invitations"),
  invite: (payload: { email: string; role: string }) =>
    apiClient.post("/api/v1/invitations", payload),
  organizations: async (): Promise<OrganizationRecord[]> => {
    const { data } = await apiClient.get<OrganizationRecord[]>(
      "/api/v1/organizations"
    );
    return data;
  },
  updateOrganization: (id: string, payload: { name: string }) =>
    apiClient.patch(`/api/v1/organizations/${id}`, payload),
  movements: async (): Promise<StockMovement[]> => {
    const { data } = await apiClient.get<Paginated<StockMovement>>(
      "/api/v1/inventory/movements"
    );
    return data.results;
  },
};
