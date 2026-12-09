import { useInventoryMovements } from "../hooks/useCatalog";

export function InventoryMovementsPage() {
  const movements = useInventoryMovements();
  const rows = movements.data?.results ?? [];

  return (
    <section className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold">Inventory Movements</h1>
        <p className="text-sm text-stone-500">Immutable ledger of every stock change.</p>
      </div>
      {movements.isPending && <p>Loading movements…</p>}
      {movements.isError && <p className="text-rose-700">Could not load movements.</p>}
      <div className="overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-stone-100 text-left">
            <tr>
              <th className="p-2">Date</th>
              <th className="p-2">SKU</th>
              <th className="p-2">Type</th>
              <th className="p-2">Quantity</th>
              <th className="p-2">Unit cost</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((movement) => (
              <tr key={movement.id} className="border-t border-stone-200">
                <td className="p-2">{new Date(movement.created_at).toLocaleDateString()}</td>
                <td className="p-2"><code>{movement.variant}</code></td>
                <td className="p-2"><span className="badge">{movement.movement_type}</span></td>
                <td className="p-2">{movement.quantity}</td>
                <td className="p-2">{movement.unit_cost}</td>
              </tr>
            ))}
            {movements.isSuccess && rows.length === 0 && (
              <tr><td colSpan={5} className="p-4 text-center text-stone-500">No movements yet.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
