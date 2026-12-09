import { useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";

import { useLogout, useOrganizations, useProfile } from "../hooks/useCatalog";
import { setActiveOrganization } from "../lib/apiClient";

interface NavItem {
  to: string;
  label: string;
  mark: string;
}

const groups: Array<{ title: string; items: NavItem[] }> = [
  {
    title: "Overview",
    items: [
      { to: "/", label: "Dashboard", mark: "D" },
      { to: "/reports", label: "Reports", mark: "R" },
      { to: "/notifications", label: "Notifications", mark: "N" },
    ],
  },
  {
    title: "Operations",
    items: [
      { to: "/products", label: "Products", mark: "P" },
      { to: "/categories", label: "Categories", mark: "C" },
      { to: "/warehouses", label: "Warehouses", mark: "W" },
      { to: "/inventory", label: "Inventory", mark: "I" },
      { to: "/stock-monitoring", label: "Stock Monitoring", mark: "S" },
      { to: "/inventory/movements", label: "Movements", mark: "M" },
      { to: "/goods-receiving", label: "Goods Receiving", mark: "G" },
    ],
  },
  {
    title: "Procurement",
    items: [
      { to: "/suppliers", label: "Suppliers", mark: "U" },
      { to: "/requisitions", label: "Requisitions", mark: "Q" },
      { to: "/purchase-orders", label: "Purchase Orders", mark: "O" },
      { to: "/approvals", label: "Approvals", mark: "A" },
      { to: "/invoices", label: "Invoices", mark: "V" },
      { to: "/payments", label: "Payments", mark: "Y" },
    ],
  },
  {
    title: "Administration",
    items: [
      { to: "/audit-logs", label: "Audit Logs", mark: "L" },
      { to: "/users", label: "Users", mark: "H" },
      { to: "/settings", label: "Settings", mark: "T" },
    ],
  },
];

function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  return (
    <aside
      className={`fixed inset-y-0 left-0 z-40 w-64 border-r border-stone-200 bg-white shadow-sm transition-transform duration-200 lg:translate-x-0 ${
        open ? "translate-x-0" : "-translate-x-full"
      }`}
    >
      <div className="flex h-16 items-center justify-between px-5">
        <NavLink to="/" className="flex items-center gap-2" onClick={onClose}>
          <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-amber-700 text-sm font-semibold text-white">
            S
          </span>
          <span className="font-semibold tracking-tight text-stone-900">StockPilot</span>
        </NavLink>
        <button
          type="button"
          aria-label="Close navigation"
          className="rounded-lg p-1 text-stone-500 hover:bg-stone-100 lg:hidden"
          onClick={onClose}
        >
          ✕
        </button>
      </div>

      <nav className="h-[calc(100vh-4rem)] overflow-y-auto px-3 pb-6">
        {groups.map((group) => (
          <div key={group.title} className="mb-5">
            <p className="px-2 py-1 text-[10px] font-semibold uppercase tracking-widest text-stone-400">
              {group.title}
            </p>
            <div className="mt-1 space-y-0.5">
              {group.items.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === "/"}
                  onClick={onClose}
                  className={({ isActive }) =>
                    `flex items-center gap-3 rounded-lg px-2 py-2 text-sm transition ${
                      isActive
                        ? "bg-amber-50 font-medium text-amber-800"
                        : "text-stone-600 hover:bg-stone-50 hover:text-stone-900"
                    }`
                  }
                >
                  <span className="flex h-6 w-6 items-center justify-center rounded-md bg-stone-100 text-[10px] font-semibold text-stone-500">
                    {item.mark}
                  </span>
                  {item.label}
                </NavLink>
              ))}
            </div>
          </div>
        ))}
      </nav>
    </aside>
  );
}

export function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const organizations = useOrganizations();
  const profile = useProfile();
  const logout = useLogout();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  return (
    <div className="min-h-screen bg-transparent">
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      {sidebarOpen && (
        <button
          type="button"
          aria-label="Close navigation overlay"
          className="fixed inset-0 z-30 bg-stone-900/20 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <div className="lg:pl-64">
        <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b border-stone-200 bg-white/90 px-4 backdrop-blur">
          <button
            type="button"
            aria-label="Open navigation"
            className="rounded-lg border border-stone-200 p-2 text-stone-600 lg:hidden"
            onClick={() => setSidebarOpen(true)}
          >
            ☰
          </button>

          <div className="hidden text-sm text-stone-400 sm:block">
            Manage your inventory and procurement
          </div>

          <div className="ml-auto flex items-center gap-3">
            <select
              aria-label="Active organization"
              className="input-field w-44"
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
            <div className="relative">
              <button
                type="button"
                aria-label="Account menu"
                aria-expanded={accountOpen}
                className="flex items-center gap-2 rounded-full border border-stone-200 bg-white py-1 pl-1 pr-3 shadow-sm transition hover:bg-stone-50"
                onClick={() => setAccountOpen((open) => !open)}
              >
                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-amber-100 text-xs font-semibold text-amber-800">
                  {(profile.data?.email ?? "A").slice(0, 1).toUpperCase()}
                </span>
                <span className="hidden text-sm text-stone-600 sm:inline">Account</span>
              </button>

              {accountOpen && (
                <div className="absolute right-0 top-11 z-30 w-56 rounded-xl border border-stone-200 bg-white p-2 shadow-lg">
                  <div className="border-b border-stone-100 px-2 pb-2">
                    <p className="truncate text-sm font-medium text-stone-800">
                      {profile.data?.email ?? "Account"}
                    </p>
                    <p className="text-xs text-stone-400">Signed in</p>
                  </div>
                  <button
                    type="button"
                    className="mt-1 w-full rounded-lg px-2 py-2 text-left text-sm text-stone-600 hover:bg-stone-50"
                    onClick={() => {
                      setAccountOpen(false);
                      navigate("/settings");
                    }}
                  >
                    Organization settings
                  </button>
                  <button
                    type="button"
                    className="w-full rounded-lg px-2 py-2 text-left text-sm text-rose-700 hover:bg-rose-50"
                    onClick={() => {
                      setAccountOpen(false);
                      logout.mutate(undefined, {
                        onSuccess: () => navigate("/login"),
                      });
                    }}
                  >
                    Sign out
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-7xl px-4 py-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
