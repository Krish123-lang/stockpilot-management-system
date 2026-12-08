import { useQueryClient } from "@tanstack/react-query";
import { Link, Outlet } from "react-router-dom";

import { useOrganizations } from "../hooks/useCatalog";
import { setActiveOrganization } from "../lib/apiClient";

const navigation = [
  { to: "/", label: "Dashboard" },
  { to: "/products", label: "Products" },
  { to: "/warehouses", label: "Warehouses" },
  { to: "/inventory", label: "Inventory" },
  { to: "/suppliers", label: "Suppliers" },
  { to: "/purchase-orders", label: "Purchase Orders" },
];

export function Layout() {
  const organizations = useOrganizations();
  const queryClient = useQueryClient();

  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 dark:border-slate-800">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3">
          <div className="flex items-center gap-8">
            <Link to="/" className="font-semibold tracking-tight">StockPilot</Link>
            <nav className="hidden gap-4 text-sm md:flex">
              {navigation.map((item) => (
                <Link key={item.to} to={item.to} className="text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white">
                  {item.label}
                </Link>
              ))}
            </nav>
          </div>
          <select
            aria-label="Active organization"
            className="rounded border border-slate-300 px-2 py-1 text-sm dark:border-slate-700 dark:bg-slate-900"
            onChange={(event) => {
              setActiveOrganization(event.target.value || null);
              void queryClient.invalidateQueries();
            }}
            value={organizations.data?.[0]?.id ?? ""}
          >
            <option value="">Organization…</option>
            {organizations.data?.map((organization) => (
              <option key={organization.id} value={organization.id}>
                {organization.name}
              </option>
            ))}
          </select>
        </div>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6">
        <Outlet />
      </main>
    </div>
  );
}
