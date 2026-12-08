import { useState } from "react";

import {
  useCreateGRN,
  useGRNs,
  usePurchaseOrders,
  useWarehouses,
} from "../hooks/useCatalog";
import type { GRNPayload } from "../types/receiving";

const RECEIVABLE = new Set([
  "approved",
  "sent",
  "acknowledged",
  "partially_received",
]);

type Quantities = Record<string, { received: string; rejected: string; damaged: string }>;

export function GoodsReceivingPage() {
  const orders = usePurchaseOrders();
  const grns = useGRNs();
  const warehouses = useWarehouses();
  const createGRN = useCreateGRN();
  const [orderId, setOrderId] = useState("");
  const [quantities, setQuantities] = useState<Quantities>({});
  const [idempotencyKey, setIdempotencyKey] = useState(() => crypto.randomUUID());

  const receivableOrders = (orders.data?.results ?? []).filter((order) =>
    RECEIVABLE.has(order.status)
  );
  const selectedOrder = (orders.data?.results ?? []).find(
    (order) => order.id === orderId
  );
  const locationFor = (warehouseId: string) =>
    warehouses.data?.results.find((w) => w.id === warehouseId)?.locations[0]?.id;

  const update = (itemId: string, field: string, value: string) => {
    setQuantities((current) => {
      const existing = current[itemId] ?? {
        received: "0",
        rejected: "0",
        damaged: "0",
      };
      return {
        ...current,
        [itemId]: { ...existing, [field]: value },
      };
    });
  };

  const submit = () => {
    if (!selectedOrder) return;
    const warehouse = selectedOrder.warehouse;
    const location = locationFor(warehouse);
    if (!location) return;

    const payload: GRNPayload = {
      purchase_order: selectedOrder.id,
      warehouse,
      location,
      notes: "",
      idempotency_key: idempotencyKey,
      items: selectedOrder.items.map((item) => {
        const values = quantities[item.id] ?? {
          received: "0",
          rejected: "0",
          damaged: "0",
        };
        return {
          po_item: item.id,
          received_quantity: values.received || "0",
          rejected_quantity: values.rejected || "0",
          damaged_quantity: values.damaged || "0",
          location,
        };
      }),
    };
    createGRN.mutate(payload, {
      onSuccess: () => {
        setOrderId("");
        setQuantities({});
        setIdempotencyKey(crypto.randomUUID());
      },
    });
  };

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Goods Receiving</h1>
        <p className="text-sm text-stone-500">
          Record partial deliveries. Rejected and damaged quantities are tracked separately.
        </p>
      </div>

      <div className="card space-y-4 p-4">
        <select
          className="input-field w-full md:w-auto"
          value={orderId}
          onChange={(event) => {
            setOrderId(event.target.value);
            setQuantities({});
            setIdempotencyKey(crypto.randomUUID());
          }}
        >
          <option value="">Select a purchase order…</option>
          {receivableOrders.map((order) => (
            <option key={order.id} value={order.id}>
              {order.number} · {order.supplier_name} · {order.status}
            </option>
          ))}
        </select>

        {selectedOrder && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-stone-100 text-left">
                <tr>
                  <th className="p-2">Variant</th>
                  <th className="p-2">Ordered</th>
                  <th className="p-2">Received</th>
                  <th className="p-2">Rejected</th>
                  <th className="p-2">Damaged</th>
                </tr>
              </thead>
              <tbody>
                {selectedOrder.items.map((item) => (
                  <tr key={item.id} className="border-t border-stone-200">
                    <td className="p-2"><code>{item.sku}</code></td>
                    <td className="p-2">{item.ordered_quantity}</td>
                    {(["received", "rejected", "damaged"] as const).map((field) => (
                      <td key={field} className="p-2">
                        <input
                          type="number"
                          min="0"
                          step="0.0001"
                          defaultValue="0"
                          className="input-field w-24"
                          onChange={(event) => update(item.id, field, event.target.value)}
                        />
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <button
          type="button"
          className="btn-primary"
          disabled={!selectedOrder || createGRN.isPending}
          onClick={submit}
        >
          {createGRN.isPending ? "Receiving…" : "Confirm receipt"}
        </button>
        {createGRN.isError && (
          <p className="text-sm text-rose-700">
            Could not receive goods. Check quantities and permissions.
          </p>
        )}
      </div>

      <div>
        <h2 className="font-medium">Goods received notes</h2>
        <ul className="mt-2 space-y-2">
          {grns.data?.results.map((grn) => (
            <li key={grn.id} className="card p-3 text-sm">
              <span className="font-medium">{grn.number}</span>{" "}
              <span className="text-stone-500">· {grn.order_number} · {grn.received_date}</span>
            </li>
          ))}
          {grns.isSuccess && grns.data.results.length === 0 && (
            <li className="text-stone-500">No GRNs yet.</li>
          )}
        </ul>
      </div>
    </section>
  );
}
