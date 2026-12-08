import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import {
  useCreateInvoice,
  useInvoices,
  usePurchaseOrders,
  useSuppliers,
} from "../hooks/useCatalog";

const schema = z.object({
  supplier: z.string().min(1),
  purchase_order: z.string().optional(),
  invoice_date: z.iso.date(),
  description: z.string().min(2),
  quantity: z.string().regex(/^\d+(\.\d{1,4})?$/, "Positive quantity"),
  unit_price: z.string().regex(/^\d+(\.\d{1,2})?$/, "Decimal amount"),
});

type FormValues = z.infer<typeof schema>;

export function InvoicesPage() {
  const invoices = useInvoices();
  const suppliers = useSuppliers();
  const orders = usePurchaseOrders();
  const createInvoice = useCreateInvoice();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { invoice_date: new Date().toISOString().slice(0, 10), unit_price: "0" },
  });

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Supplier Invoices</h1>
        <p className="text-sm text-stone-500">
          Invoice tracking with three-way match flags against purchase orders and receipts.
        </p>
      </div>

      <form
        className="grid gap-3 rounded-2xl border border-stone-200 bg-white p-4 shadow-sm md:grid-cols-6"
        onSubmit={handleSubmit((values) => {
          const order = (orders.data?.results ?? []).find(
            (item) => item.id === values.purchase_order
          );
          createInvoice.mutate(
            {
              supplier: values.supplier,
              purchase_order: values.purchase_order || undefined,
              invoice_date: values.invoice_date,
              items: [
                {
                  description: values.description,
                  quantity: values.quantity,
                  unit_price: values.unit_price,
                  po_item: order?.items[0]?.id,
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
        <select {...register("purchase_order")} className="input-field">
          <option value="">No PO</option>
          {orders.data?.results.map((item) => (
            <option key={item.id} value={item.id}>{item.number}</option>
          ))}
        </select>
        <input {...register("invoice_date")} type="date" className="input-field" />
        <input {...register("description")} placeholder="Description" className="input-field" />
        <input {...register("quantity")} placeholder="Quantity" className="input-field" />
        <button type="submit" className="btn-primary">Add invoice</button>
        {(errors.supplier || errors.invoice_date || errors.description || errors.quantity || errors.unit_price) && (
          <p className="text-sm text-rose-700 md:col-span-6">Check the form fields.</p>
        )}
        {createInvoice.isError && (
          <p className="text-sm text-rose-700 md:col-span-6">Could not create invoice.</p>
        )}
      </form>

      {invoices.isPending && <p>Loading invoices…</p>}
      {invoices.isSuccess && invoices.data.results.length === 0 && (
        <p className="text-stone-500">No invoices yet.</p>
      )}
      <div className="space-y-3">
        {invoices.data?.results.map((invoice) => (
          <article key={invoice.id} className="card flex items-center justify-between p-4">
            <div>
              <h2 className="font-medium">{invoice.number}</h2>
              <p className="text-xs text-stone-500">
                {invoice.supplier_name} · {invoice.invoice_date} · outstanding {invoice.outstanding} {invoice.currency}
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="badge">{invoice.status}</span>
              {invoice.flags.length > 0 && (
                <span className="badge bg-rose-50 text-rose-700">
                  {invoice.flags.length} mismatch flag(s)
                </span>
              )}
              <span className="text-sm text-stone-600">{invoice.grand_total}</span>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
