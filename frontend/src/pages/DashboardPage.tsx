import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useDashboard, useWarehouses } from "../hooks/useCatalog";
import type { DashboardFilters } from "../types/dashboard";

const PIE_COLORS = ["#B45309", "#DC2626", "#78716C"];

export function DashboardPage() {
  const [filters, setFilters] = useState<DashboardFilters>({});
  const dashboard = useDashboard(filters);
  const warehouses = useWarehouses();
  const data = dashboard.data;

  const stockPie = data
    ? [
        { name: "Healthy", value: Math.max(data.active_skus - data.low_stock - data.out_of_stock, 0) },
        { name: "Low stock", value: data.low_stock },
        { name: "Out of stock", value: data.out_of_stock },
      ]
    : [];

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold">Dashboard</h1>
          <p className="text-sm text-stone-500">Live operational overview from your organization's data.</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <input
            type="date"
            aria-label="From date"
            className="input-field"
            value={filters.date_from ?? ""}
            onChange={(event) =>
              setFilters((current) => ({ ...current, date_from: event.target.value || undefined }))
            }
          />
          <input
            type="date"
            aria-label="To date"
            className="input-field"
            value={filters.date_to ?? ""}
            onChange={(event) =>
              setFilters((current) => ({ ...current, date_to: event.target.value || undefined }))
            }
          />
          <select
            aria-label="Warehouse"
            className="input-field"
            value={filters.warehouse ?? ""}
            onChange={(event) =>
              setFilters((current) => ({ ...current, warehouse: event.target.value || undefined }))
            }
          >
            <option value="">All warehouses</option>
            {warehouses.data?.results.map((warehouse) => (
              <option key={warehouse.id} value={warehouse.id}>{warehouse.name}</option>
            ))}
          </select>
          <button type="button" className="btn-secondary" onClick={() => setFilters({})}>
            Clear
          </button>
        </div>
      </div>

      {dashboard.isPending && <p className="text-sm text-stone-500">Loading dashboard…</p>}
      {dashboard.isError && (
        <p className="text-sm text-rose-700">Could not load dashboard data.</p>
      )}

      {data && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              ["Products", data.total_products],
              ["Active SKUs", data.active_skus],
              ["Suppliers", data.total_suppliers],
              ["Warehouses", data.total_warehouses],
              ["Inventory value", data.inventory_value],
              ["Low stock", data.low_stock],
              ["Out of stock", data.out_of_stock],
              ["Inventory turnover", data.inventory_turnover],
            ].map(([label, value]) => (
              <article key={String(label)} className="card p-4">
                <p className="text-xs uppercase tracking-wider text-stone-500">{label}</p>
                <p className="mt-1 text-xl font-semibold text-stone-900">{value}</p>
              </article>
            ))}
          </div>

          <div className="grid gap-4 lg:grid-cols-3">
            <article className="card p-4">
              <h2 className="font-medium">Monthly purchasing</h2>
              <div className="mt-3 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.monthly_purchasing}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E7E5E4" />
                    <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="total" fill="#B45309" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </article>

            <article className="card p-4">
              <h2 className="font-medium">Top issued products</h2>
              <div className="mt-3 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.top_issued} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="#E7E5E4" />
                    <XAxis type="number" tick={{ fontSize: 11 }} />
                    <YAxis dataKey="sku" type="category" width={80} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="quantity" fill="#92400E" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </article>

            <article className="card p-4">
              <h2 className="font-medium">Stock health</h2>
              <div className="mt-3 h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={stockPie} dataKey="value" nameKey="name" outerRadius={80} label>
                      {stockPie.map((entry, index) => (
                        <Cell key={entry.name} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Legend />
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </article>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <article className="card p-4">
              <h2 className="font-medium">Recent movements</h2>
              <ul className="mt-2 space-y-1 text-sm">
                {data.recent_movements.map((movement, index) => (
                  <li key={index} className="flex justify-between border-b border-stone-100 py-1">
                    <span>{movement.sku} · {movement.type}</span>
                    <span>{movement.quantity} · {movement.date}</span>
                  </li>
                ))}
                {data.recent_movements.length === 0 && <li className="text-stone-500">No movements yet.</li>}
              </ul>
            </article>
            <article className="card p-4">
              <h2 className="font-medium">Recent purchase orders</h2>
              <ul className="mt-2 space-y-1 text-sm">
                {data.recent_orders.map((order, index) => (
                  <li key={index} className="flex justify-between border-b border-stone-100 py-1">
                    <span>{order.number} · {order.supplier}</span>
                    <span>{order.status} · {order.grand_total}</span>
                  </li>
                ))}
                {data.recent_orders.length === 0 && <li className="text-stone-500">No orders yet.</li>}
              </ul>
            </article>
          </div>

          <article className="card p-4">
            <h2 className="font-medium">Period comparison</h2>
            <div className="mt-2 grid gap-4 sm:grid-cols-2 text-sm">
              <p>
                Purchase orders: <strong>{data.comparison.orders_current}</strong> vs{" "}
                {data.comparison.orders_previous} previous period
              </p>
              <p>
                Stock movements: <strong>{data.comparison.movements_current}</strong> vs{" "}
                {data.comparison.movements_previous} previous period
              </p>
              <p>Pending orders: {data.pending_orders}</p>
              <p>Awaiting approval: {data.awaiting_approval}</p>
              <p>Partially received: {data.partially_received}</p>
              <p>Slow/dead stock items: {data.slow_moving.length}</p>
            </div>
          </article>
        </>
      )}
    </section>
  );
}
