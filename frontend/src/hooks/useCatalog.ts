import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { catalogService } from "../services/catalog";
import { inventoryService } from "../services/inventory";
import { supplierService } from "../services/suppliers";
import { procurementService } from "../services/procurement";
import { receivingService } from "../services/receiving";
import { financeService } from "../services/finance";
import { monitoringService } from "../services/monitoring";
import { notificationService } from "../services/notifications";
import { reportService } from "../services/reports";
import type { DashboardFilters } from "../types/dashboard";
import { adminService } from "../services/admin";
import {
  getOrganizations,
  getProfile,
  login,
  logout,
  refreshAccessToken,
  type LoginPayload,
} from "../services/auth";
import { setSessionReady } from "../lib/session";
import {
  apiClient,
  hasAccessToken,
  setAccessToken,
  setActiveOrganization,
} from "../lib/apiClient";

export function useProducts(search: string) {
  return useQuery({
    queryKey: ["products", search],
    queryFn: () => catalogService.products(search),
  });
}

export function useCategories() {
  return useQuery({ queryKey: ["categories"], queryFn: catalogService.categories });
}

export function useWarehouses() {
  return useQuery({ queryKey: ["warehouses"], queryFn: catalogService.warehouses });
}

export function useCreateCategory() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: catalogService.createCategory,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["categories"] }),
  });
}

export function useCreateProduct() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: catalogService.createProduct,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["products"] }),
  });
}

export function useCreateWarehouse() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: catalogService.createWarehouse,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["warehouses"] }),
  });
}

export function useLogin() {
  return useMutation({
    mutationFn: (payload: LoginPayload) => login(payload),
    onSuccess: async () => {
      const organizations = await getOrganizations();
      if (organizations.length > 0) {
        setActiveOrganization(organizations[0].id);
      }
      setSessionReady(true);
    },
  });
}

export function useSessionRestore() {
  return useMutation({
    mutationFn: async () => {
      await refreshAccessToken();
      const organizations = await getOrganizations();
      if (organizations.length > 0) {
        setActiveOrganization(organizations[0].id);
      }
    },
    onSettled: () => setSessionReady(true),
  });
}

export function useProfile() {
  return useQuery({
    queryKey: ["profile"],
    queryFn: getProfile,
    enabled: hasAccessToken(),
  });
}

export function useLogout() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: logout,
    onSettled: () => {
      setAccessToken(null);
      setActiveOrganization(null);
      queryClient.clear();
    },
  });
}

export function useVariants() {
  return useQuery({
    queryKey: ["variants"],
    queryFn: async () => {
      const { data } = await apiClient.get<{
        results: { id: string; name: string; sku: string }[];
      }>("/api/v1/product-variants");
      return data.results;
    },
  });
}

function invalidateInventory(queryClient: ReturnType<typeof useQueryClient>) {
  void queryClient.invalidateQueries({ queryKey: ["inventory"] });
  void queryClient.invalidateQueries({ queryKey: ["inventory-movements"] });
}

export function useReceiveStock() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: inventoryService.receive,
    onSuccess: () => invalidateInventory(queryClient),
  });
}

export function useAdjustStock() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: inventoryService.adjust,
    onSuccess: () => invalidateInventory(queryClient),
  });
}

export function useTransferStock() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: inventoryService.transfer,
    onSuccess: () => invalidateInventory(queryClient),
  });
}

export function useInventoryBalances() {
  return useQuery({
    queryKey: ["inventory"],
    queryFn: inventoryService.balances,
  });
}

export function useInventoryMovements() {
  return useQuery({
    queryKey: ["inventory-movements"],
    queryFn: inventoryService.movements,
  });
}

export function useSuppliers() {
  return useQuery({ queryKey: ["suppliers"], queryFn: supplierService.list });
}

export function useCreateSupplier() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: supplierService.create,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["suppliers"] }),
  });
}

export function useRequisitions() {
  return useQuery({
    queryKey: ["requisitions"],
    queryFn: procurementService.requisitions,
  });
}

export function usePurchaseOrders() {
  return useQuery({
    queryKey: ["purchase-orders"],
    queryFn: procurementService.purchaseOrders,
  });
}

export function useCreateRequisition() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: procurementService.createRequisition,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["requisitions"] }),
  });
}

export function useRequisitionAction() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, action }: { id: string; action: string }) =>
      procurementService.requisitionAction(id, action),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["requisitions"] }),
  });
}

export function useCreatePurchaseOrder() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: procurementService.createPurchaseOrder,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["purchase-orders"] }),
  });
}

export function usePurchaseOrderAction() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, action }: { id: string; action: string }) =>
      procurementService.purchaseOrderAction(id, action),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["purchase-orders"] }),
  });
}

export function useGRNs() {
  return useQuery({ queryKey: ["grns"], queryFn: receivingService.list });
}

export function useCreateGRN() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: receivingService.create,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["grns"] });
      void queryClient.invalidateQueries({ queryKey: ["purchase-orders"] });
      void queryClient.invalidateQueries({ queryKey: ["inventory"] });
      void queryClient.invalidateQueries({ queryKey: ["inventory-movements"] });
    },
  });
}

export function useInvoices() {
  return useQuery({ queryKey: ["invoices"], queryFn: financeService.invoices });
}

export function usePayments() {
  return useQuery({ queryKey: ["payments"], queryFn: financeService.payments });
}

export function useCreateInvoice() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: financeService.createInvoice,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["invoices"] }),
  });
}

export function useRecordPayment() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: financeService.recordPayment,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["payments"] });
      void queryClient.invalidateQueries({ queryKey: ["invoices"] });
    },
  });
}

export function useStockAlerts() {
  return useQuery({ queryKey: ["stock-alerts"], queryFn: monitoringService.alerts });
}

export function useReorderSuggestions() {
  return useQuery({
    queryKey: ["reorder-suggestions"],
    queryFn: monitoringService.suggestions,
  });
}

export function useRefreshSuggestions() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: monitoringService.refresh,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["reorder-suggestions"] });
      void queryClient.invalidateQueries({ queryKey: ["stock-alerts"] });
    },
  });
}

export function useNotifications() {
  return useQuery({ queryKey: ["notifications"], queryFn: notificationService.list });
}

export function useMarkNotificationRead() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: notificationService.markRead,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });
}

export function useNotificationPreferences() {
  return useQuery({
    queryKey: ["notification-preferences"],
    queryFn: notificationService.preferences,
  });
}

export function useUpdateNotificationPreferences() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: notificationService.updatePreferences,
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["notification-preferences"] }),
  });
}

export function useAuditLogs() {
  return useQuery({ queryKey: ["audit-logs"], queryFn: adminService.auditLogs });
}

export function useMemberships() {
  return useQuery({ queryKey: ["memberships"], queryFn: adminService.memberships });
}

export function useRoles() {
  return useQuery({ queryKey: ["roles"], queryFn: adminService.roles });
}

export function useInvitationCreate() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: { email: string; role: string }) => adminService.invite(payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["memberships"] }),
  });
}

export function useUpdateMembership() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, payload }: { id: string; payload: { role: string; is_active: boolean } }) =>
      adminService.updateMembership(id, payload),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["memberships"] }),
  });
}

export function useOrganizations() {
  return useQuery({ queryKey: ["organizations"], queryFn: adminService.organizations });
}

export function useUpdateOrganization() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, name }: { id: string; name: string }) =>
      adminService.updateOrganization(id, { name }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["organizations"] }),
  });
}

export function useReportList() {
  return useQuery({ queryKey: ["reports"], queryFn: reportService.list });
}

export function useDashboard(filters: DashboardFilters) {
  return useQuery({
    queryKey: ["dashboard", filters],
    queryFn: () => reportService.dashboard(filters),
  });
}

export function useReport(report: string) {
  return useQuery({
    queryKey: ["report", report],
    queryFn: () => reportService.view(report),
    enabled: Boolean(report),
  });
}
