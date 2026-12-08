import { useHealth } from "../hooks/useHealth";

const placeholders = [
  "Total products",
  "Active SKUs",
  "Inventory value",
  "Low-stock products",
  "Pending purchase orders",
];

export function DashboardPage() {
  const health = useHealth();

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <p className="text-sm text-stone-500">
          Operational overview. All metrics come from the backend API.
        </p>
      </div>

      <div className="rounded border border-stone-200 p-4 text-sm">
        {health.isPending && <span>Checking backend connection…</span>}
        {health.isError && (
          <span className="text-red-600">Backend unavailable. Check the API.</span>
        )}
        {health.isSuccess && (
          <span>
            Backend status: <strong>{health.data.status}</strong>
          </span>
        )}
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {placeholders.map((label) => (
          <div
            key={label}
            className="rounded border border-stone-200 p-4"
          >
            <p className="text-xs uppercase tracking-wide text-stone-500">{label}</p>
            <p className="mt-2 text-xl font-semibold text-stone-400">—</p>
          </div>
        ))}
      </div>
    </section>
  );
}


