import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import {
  useCreatePurchaseOrder,
  usePurchaseOrderAction,
  usePurchaseOrders,
  useSuppliers,
  useVariants,
  useWarehouses,
} from "../hooks/useCatalog";
import { apiError } from "../lib/errors";

const schema = z.object({
  supplier: z.string().min(1),
  warehouse: z.string().min(1),
  variant: z.string().min(1),
  quantity: z.string().regex(/^\d+(\.\d{1,4})?$/, "Positive quantity"),
  unit_cost: z.string().regex(/^\d+(\.\d{1,2})?$/, "Decimal amount"),
  order_date: z.iso.date(),
});

type FormValues = z.infer<typeof schema>;

export function PurchaseOrdersPage() {
  const orders = usePurchaseOrders();
  const suppliers = useSuppliers();
  const warehouses = useWarehouses();
  const variants = useVariants();
  const createOrder = useCreatePurchaseOrder();
  const action = usePurchaseOrderAction();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { order_date: new Date().toISOString().slice(0, 10), unit_cost: "0" },
  });

  const actionsFor = (status: string) => {
    if (status === "draft") return ["submit", "cancel"];
    if (status === "pending_approval") return ["approve", "cancel"];
    if (status === "approved") return ["send", "cancel"];
    if (status === "sent") return ["acknowledge", "cancel"];
    if (status === "acknowledged") return ["cancel"];
    return [];
  };

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Purchase Orders</h1>
        <p className="text-sm text-stone-500">Draft, approve and send orders; transitions are enforced server-side.</p>
      </div>

      <form
        className="grid gap-3 rounded-2xl border border-stone-200 bg-white p-4 shadow-sm md:grid-cols-6"
        onSubmit={handleSubmit((values) => {
          createOrder.mutate(
            {
              supplier: values.supplier,
              warehouse: values.warehouse,
              order_date: values.order_date,
              items: [
                {
                  variant: values.variant,
                  ordered_quantity: values.quantity,
                  unit_cost: values.unit_cost,
                },
              ],
            },
            { onSuccess: () => reset() }
          );
        })}
      >
        <select {...register("supplier")} className="input-field">
          <option value="">Supplier…</option>
          {suppliers.data?.results.map((item) => (
            <option key={item.id} value={item.id}>{item.name}</option>
          ))}
        </select>
        <select {...register("warehouse")} className="input-field">
          <option value="">Warehouse…</option>
          {warehouses.data?.results.map((item) => (
            <option key={item.id} value={item.id}>{item.name}</option>
          ))}
        </select>
        <select {...register("variant")} className="input-field">
          <option value="">Variant…</option>
          {variants.data?.map((item) => (
            <option key={item.id} value={item.id}>{item.sku}</option>
          ))}
        </select>
        <input {...register("quantity")} placeholder="Quantity" className="input-field" />
        <input {...register("unit_cost")} placeholder="Unit cost" className="input-field" />
        <button type="submit" className="btn-primary">Create order</button>
        {(errors.supplier || errors.warehouse || errors.variant || errors.quantity || errors.unit_cost || errors.order_date) && (
          <p className="text-sm text-rose-700 md:col-span-6">Check the form fields.</p>
        )}
        {createOrder.isError && (
          <p className="text-sm text-rose-700 md:col-span-6">Could not create order.</p>
        )}
      </form>

      {orders.isPending && <p>Loading purchase orders…</p>}
      {orders.isSuccess && orders.data.results.length === 0 && (
        <p className="text-stone-500">No purchase orders yet.</p>
      )}
      <div className="space-y-3">
        {orders.data?.results.map((order) => (
          <article key={order.id} className="card flex items-center justify-between p-4">
            <div>
              <h2 className="font-medium">{order.number}</h2>
              <p className="text-xs text-stone-500">
                {order.supplier_name} · {order.items.length} item(s) · {order.grand_total} {order.currency}
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="badge">{order.status}</span>
              {actionsFor(order.status).map((name) => (
                <button
                  key={name}
                  type="button"
                  className="btn-secondary"
                  onClick={() => action.mutate({ id: order.id, action: name })}
                >
                  {name}
                </button>
              ))}
            </div>
          </article>
        ))}
      </div>
      {action.isError && <p className="text-sm text-rose-700">{apiError(action.error)}</p>}
    </section>
  );
}
