import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import {
  useAdjustStock,
  useInventoryBalances,
  useInventoryMovements,
  useReceiveStock,
  useTransferStock,
  useVariants,
  useWarehouses,
} from "../hooks/useCatalog";

const receiptSchema = z.object({
  variant: z.string().min(1),
  warehouse: z.string().min(1),
  quantity: z.string().regex(/^\d+(\.\d{1,4})?$/, "Positive quantity"),
  unit_cost: z.string().regex(/^\d+(\.\d{1,2})?$/, "Decimal amount"),
});

const adjustmentSchema = z.object({
  variant: z.string().min(1),
  warehouse: z.string().min(1),
  quantity_delta: z.string().regex(/^-?\d+(\.\d{1,4})?$/, "Signed quantity"),
  reason: z.string().min(3),
});

const transferSchema = z.object({
  variant: z.string().min(1),
  from_warehouse: z.string().min(1),
  to_warehouse: z.string().min(1),
  quantity: z.string().regex(/^\d+(\.\d{1,4})?$/, "Positive quantity"),
});

type ReceiptForm = z.infer<typeof receiptSchema>;
type AdjustmentForm = z.infer<typeof adjustmentSchema>;
type TransferForm = z.infer<typeof transferSchema>;

const inputClass = "rounded border p-2 text-sm dark:bg-slate-900";

export function InventoryPage() {
  const balances = useInventoryBalances();
  const movements = useInventoryMovements();
  const variants = useVariants();
  const warehouses = useWarehouses();
  const receive = useReceiveStock();
  const adjust = useAdjustStock();
  const transfer = useTransferStock();

  const receiptForm = useForm<ReceiptForm>({
    resolver: zodResolver(receiptSchema),
    defaultValues: { unit_cost: "0" },
  });
  const adjustmentForm = useForm<AdjustmentForm>({
    resolver: zodResolver(adjustmentSchema),
  });
  const transferForm = useForm<TransferForm>({
    resolver: zodResolver(transferSchema),
  });

  const locationFor = (warehouseId: string) => {
    const warehouse = warehouses.data?.results.find((item) => item.id === warehouseId);
    return warehouse?.locations[0]?.id;
  };

  const variantOptions = variants.data ?? [];
  const warehouseOptions = warehouses.data?.results ?? [];
  const actionError = receive.isError || adjust.isError || transfer.isError;

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Inventory</h1>
        <p className="text-sm text-slate-500">
          Balances are snapshots; every change is recorded as an immutable movement.
        </p>
      </div>

      <div className="overflow-x-auto rounded border border-slate-200 dark:border-slate-800">
        <table className="w-full text-sm">
          <thead className="bg-slate-100 text-left dark:bg-slate-900">
            <tr>
              <th className="p-2">SKU</th><th className="p-2">Warehouse</th>
              <th className="p-2">On hand</th><th className="p-2">Reserved</th>
              <th className="p-2">Available</th><th className="p-2">Damaged</th>
              <th className="p-2">Avg cost</th>
            </tr>
          </thead>
          <tbody>
            {balances.data?.results.map((balance) => (
              <tr key={balance.id} className="border-t border-slate-200 dark:border-slate-800">
                <td className="p-2"><code>{balance.variant_sku}</code></td>
                <td className="p-2">
                  {warehouseOptions.find((w) => w.id === balance.warehouse)?.name ?? "—"}
                </td>
                <td className="p-2">{balance.on_hand}</td>
                <td className="p-2">{balance.reserved}</td>
                <td className="p-2 font-medium">{balance.available}</td>
                <td className="p-2">{balance.damaged}</td>
                <td className="p-2">{balance.average_cost}</td>
              </tr>
            ))}
            {balances.isSuccess && balances.data.results.length === 0 && (
              <tr><td colSpan={7} className="p-4 text-center text-slate-500">No stock yet. Receive goods below.</td></tr>
            )}
          </tbody>
        </table>
        {balances.isPending && <p className="p-4 text-sm">Loading balances…</p>}
        {balances.isError && <p className="p-4 text-sm text-red-600">Could not load balances.</p>}
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <form
          className="space-y-2 rounded border border-slate-200 p-4 dark:border-slate-800"
          onSubmit={receiptForm.handleSubmit((values) => {
            const location = locationFor(values.warehouse);
            if (!location) return;
            receive.mutate({
              variant: values.variant,
              warehouse: values.warehouse,
              location,
              quantity: values.quantity,
              unit_cost: values.unit_cost,
            });
          })}
        >
          <h2 className="font-medium">Receive stock</h2>
          <select {...receiptForm.register("variant")} className={inputClass}>
            <option value="">Variant…</option>
            {variantOptions.map((variant) => (
              <option key={variant.id} value={variant.id}>{variant.sku}</option>
            ))}
          </select>
          <select {...receiptForm.register("warehouse")} className={inputClass}>
            <option value="">Warehouse…</option>
            {warehouseOptions.map((warehouse) => (
              <option key={warehouse.id} value={warehouse.id}>{warehouse.name}</option>
            ))}
          </select>
          <input {...receiptForm.register("quantity")} placeholder="Quantity" className={inputClass} />
          <input {...receiptForm.register("unit_cost")} placeholder="Unit cost" className={inputClass} />
          <button type="submit" className="rounded bg-slate-900 px-3 py-2 text-sm text-white dark:bg-slate-100 dark:text-slate-900">Receive</button>
        </form>

        <form
          className="space-y-2 rounded border border-slate-200 p-4 dark:border-slate-800"
          onSubmit={adjustmentForm.handleSubmit((values) => {
            const location = locationFor(values.warehouse);
            if (!location) return;
            adjust.mutate({
              variant: values.variant,
              warehouse: values.warehouse,
              location,
              quantity_delta: values.quantity_delta,
              reason: values.reason,
            });
          })}
        >
          <h2 className="font-medium">Adjust stock</h2>
          <select {...adjustmentForm.register("variant")} className={inputClass}>
            <option value="">Variant…</option>
            {variantOptions.map((variant) => (
              <option key={variant.id} value={variant.id}>{variant.sku}</option>
            ))}
          </select>
          <select {...adjustmentForm.register("warehouse")} className={inputClass}>
            <option value="">Warehouse…</option>
            {warehouseOptions.map((warehouse) => (
              <option key={warehouse.id} value={warehouse.id}>{warehouse.name}</option>
            ))}
          </select>
          <input {...adjustmentForm.register("quantity_delta")} placeholder="Delta (+/-)" className={inputClass} />
          <input {...adjustmentForm.register("reason")} placeholder="Reason" className={inputClass} />
          <button type="submit" className="rounded bg-slate-900 px-3 py-2 text-sm text-white dark:bg-slate-100 dark:text-slate-900">Adjust</button>
        </form>

        <form
          className="space-y-2 rounded border border-slate-200 p-4 dark:border-slate-800"
          onSubmit={transferForm.handleSubmit((values) => {
            const fromLocation = locationFor(values.from_warehouse);
            const toLocation = locationFor(values.to_warehouse);
            if (!fromLocation || !toLocation) return;
            transfer.mutate({
              variant: values.variant,
              from_warehouse: values.from_warehouse,
              from_location: fromLocation,
              to_warehouse: values.to_warehouse,
              to_location: toLocation,
              quantity: values.quantity,
            });
          })}
        >
          <h2 className="font-medium">Transfer stock</h2>
          <select {...transferForm.register("variant")} className={inputClass}>
            <option value="">Variant…</option>
            {variantOptions.map((variant) => (
              <option key={variant.id} value={variant.id}>{variant.sku}</option>
            ))}
          </select>
          <select {...transferForm.register("from_warehouse")} className={inputClass}>
            <option value="">From…</option>
            {warehouseOptions.map((warehouse) => (
              <option key={warehouse.id} value={warehouse.id}>{warehouse.name}</option>
            ))}
          </select>
          <select {...transferForm.register("to_warehouse")} className={inputClass}>
            <option value="">To…</option>
            {warehouseOptions.map((warehouse) => (
              <option key={warehouse.id} value={warehouse.id}>{warehouse.name}</option>
            ))}
          </select>
          <input {...transferForm.register("quantity")} placeholder="Quantity" className={inputClass} />
          <button type="submit" className="rounded bg-slate-900 px-3 py-2 text-sm text-white dark:bg-slate-100 dark:text-slate-900">Transfer</button>
        </form>
      </div>

      {actionError && <p className="text-sm text-red-600">Check the form values and your permissions.</p>}

      <div>
        <h2 className="font-medium">Recent movements</h2>
        <ul className="mt-2 space-y-1 text-sm">
          {movements.data?.results.map((movement) => (
            <li key={movement.id} className="flex justify-between rounded border border-slate-200 p-2 dark:border-slate-800">
              <span>{movement.movement_type}</span>
              <span>{movement.quantity} · {new Date(movement.created_at).toLocaleString()}</span>
            </li>
          ))}
          {movements.isSuccess && movements.data.results.length === 0 && (
            <li className="text-slate-500">No movements yet.</li>
          )}
        </ul>
      </div>
    </section>
  );
}
