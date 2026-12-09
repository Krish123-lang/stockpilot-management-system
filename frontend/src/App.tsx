import { QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Route, Routes } from "react-router-dom";

import { Layout } from "./components/Layout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { SessionBootstrap } from "./components/SessionBootstrap";
import { queryClient } from "./lib/queryClient";
import { ApprovalInboxPage } from "./pages/ApprovalInboxPage";
import { AuditLogsPage } from "./pages/AuditLogsPage";
import { CategoriesPage } from "./pages/CategoriesPage";
import { DashboardPage } from "./pages/DashboardPage";
import { InventoryMovementsPage } from "./pages/InventoryMovementsPage";
import { GoodsReceivingPage } from "./pages/GoodsReceivingPage";
import { InvoicesPage } from "./pages/InvoicesPage";
import { PaymentsPage } from "./pages/PaymentsPage";
import { InventoryPage } from "./pages/InventoryPage";
import { LoginPage } from "./pages/LoginPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { ReportsPage } from "./pages/ReportsPage";
import { OrganizationSettingsPage } from "./pages/OrganizationSettingsPage";
import { UserManagementPage } from "./pages/UserManagementPage";
import { ProductsPage } from "./pages/ProductsPage";
import { SmartStockPage } from "./pages/SmartStockPage";
import { PurchaseOrdersPage } from "./pages/PurchaseOrdersPage";
import { RequisitionsPage } from "./pages/RequisitionsPage";
import { ResourceDetailRoute } from "./pages/ResourceDetailRoute";
import { SuppliersPage } from "./pages/SuppliersPage";
import { WarehousesPage } from "./pages/WarehousesPage";

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <SessionBootstrap />
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route element={<ProtectedRoute />}>
            <Route element={<Layout />}>
              <Route index element={<DashboardPage />} />
              <Route path="products" element={<ProductsPage />} />
              <Route path="categories" element={<CategoriesPage />} />
              <Route path="warehouses" element={<WarehousesPage />} />
              <Route path="inventory" element={<InventoryPage />} />
              <Route path="stock-monitoring" element={<SmartStockPage />} />
              <Route path="suppliers" element={<SuppliersPage />} />
              <Route path="purchase-orders" element={<PurchaseOrdersPage />} />
              <Route path="goods-receiving" element={<GoodsReceivingPage />} />
              <Route path="invoices" element={<InvoicesPage />} />
              <Route path="payments" element={<PaymentsPage />} />
              <Route path="notifications" element={<NotificationsPage />} />
              <Route path="inventory/movements" element={<InventoryMovementsPage />} />
              <Route path="approvals" element={<ApprovalInboxPage />} />
              <Route path="audit-logs" element={<AuditLogsPage />} />
              <Route path="users" element={<UserManagementPage />} />
              <Route path="settings" element={<OrganizationSettingsPage />} />
              <Route
                path="products/:id"
                element={<ResourceDetailRoute title="Product details" path={(id) => `/api/v1/products/${id}`} />}
              />
              <Route
                path="warehouses/:id"
                element={<ResourceDetailRoute title="Warehouse details" path={(id) => `/api/v1/warehouses/${id}`} />}
              />
              <Route
                path="suppliers/:id"
                element={<ResourceDetailRoute title="Supplier details" path={(id) => `/api/v1/suppliers/${id}`} />}
              />
              <Route
                path="requisitions/:id"
                element={<ResourceDetailRoute title="Requisition details" path={(id) => `/api/v1/requisitions/${id}`} />}
              />
              <Route
                path="goods-received-notes/:id"
                element={<ResourceDetailRoute title="GRN details" path={(id) => `/api/v1/goods-received-notes/${id}`} />}
              />
              <Route path="reports" element={<ReportsPage />} />
              <Route path="requisitions" element={<RequisitionsPage />} />
            </Route>
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}


