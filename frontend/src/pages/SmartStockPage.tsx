import {
  useReorderSuggestions,
  useRefreshSuggestions,
  useStockAlerts,
} from "../hooks/useCatalog";

const alertLabels: Record<string, string> = {
  low_stock: "Low stock",
  out_of_stock: "Out of stock",
  overstock: "Overstock",
  slow_moving: "Slow moving",
  dead_stock: "Dead stock",
};

export function SmartStockPage() {
  const alerts = useStockAlerts();
  const suggestions = useReorderSuggestions();
  const refresh = useRefreshSuggestions();

  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Stock Monitoring</h1>
          <p className="text-sm text-stone-500">
            Deterministic alerts and reorder suggestions from real stock movements.
          </p>
        </div>
        <button
          type="button"
          className="btn-secondary"
          disabled={refresh.isPending}
          onClick={() => refresh.mutate()}
        >
          {refresh.isPending ? "Recalculating…" : "Recalculate"}
        </button>
      </div>

      <div>
        <h2 className="font-medium">Alerts</h2>
        <div className="mt-2 grid gap-3 md:grid-cols-2 lg:grid-cols-3">
          {alerts.data?.map((alert, index) => (
            <article key={`${alert.sku}-${alert.type}-${index}`} className="card p-4">
              <div className="flex items-center justify-between">
                <code className="text-sm">{alert.sku}</code>
                <span className="badge bg-amber-50 text-amber-800">
                  {alertLabels[alert.type] ?? alert.type}
                </span>
              </div>
              <p className="mt-1 text-xs text-stone-500">
                {alert.warehouse}
                {alert.quantity !== undefined && ` · ${alert.quantity} on hand`}
                {alert.idle_days !== undefined && ` · idle ${alert.idle_days ?? "—"} days`}
              </p>
            </article>
          ))}
          {alerts.isSuccess && alerts.data.length === 0 && (
            <p className="text-stone-500">No stock alerts right now.</p>
          )}
          {alerts.isPending && <p>Loading alerts…</p>}
        </div>
      </div>

      <div>
        <h2 className="font-medium">Reorder suggestions</h2>
        <div className="mt-2 overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm">
          <table className="w-full text-sm">
            <thead className="bg-stone-100 text-left">
              <tr>
                <th className="p-2">SKU</th>
                <th className="p-2">Warehouse</th>
                <th className="p-2">Available</th>
                <th className="p-2">Avg demand</th>
                <th className="p-2">Lead time</th>
                <th className="p-2">Safety</th>
                <th className="p-2">Reorder point</th>
                <th className="p-2">Incoming</th>
                <th className="p-2">Suggested order</th>
              </tr>
            </thead>
            <tbody>
              {suggestions.data?.results.map((item) => (
                <tr key={item.id} className="border-t border-stone-200">
                  <td className="p-2"><code>{item.sku}</code></td>
                  <td className="p-2">{item.warehouse_name}</td>
                  <td className="p-2">{item.available}</td>
                  <td className="p-2">{item.average_daily_demand}/day</td>
                  <td className="p-2">{item.lead_time_days}d</td>
                  <td className="p-2">{item.safety_stock}</td>
                  <td className="p-2">{item.reorder_point}</td>
                  <td className="p-2">{item.incoming_quantity}</td>
                  <td className="p-2 font-medium">{item.suggested_order_quantity}</td>
                </tr>
              ))}
              {suggestions.isSuccess && suggestions.data.results.length === 0 && (
                <tr>
                  <td colSpan={9} className="p-4 text-center text-stone-500">
                    No suggestions yet. Click “Recalculate”.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        {refresh.isError && (
          <p className="text-sm text-rose-700">Could not recalculate suggestions.</p>
        )}
      </div>
    </section>
  );
}
