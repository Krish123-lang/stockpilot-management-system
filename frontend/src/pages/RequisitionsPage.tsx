import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import {
  useCreateRequisition,
  useRequisitionAction,
  useRequisitions,
  useVariants,
  useWarehouses,
} from "../hooks/useCatalog";
import { apiError } from "../lib/errors";

const schema = z.object({
  warehouse: z.string().min(1),
  variant: z.string().min(1),
  quantity: z.string().regex(/^\d+(\.\d{1,4})?$/, "Positive quantity"),
  justification: z.string().min(3),
});

type FormValues = z.infer<typeof schema>;

const inputClass = "input-field";

export function RequisitionsPage() {
  const requisitions = useRequisitions();
  const variants = useVariants();
  const warehouses = useWarehouses();
  const createRequisition = useCreateRequisition();
  const action = useRequisitionAction();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const actionsFor = (status: string) => {
    if (status === "draft") return ["submit", "cancel"];
    if (status === "submitted") return ["approve", "reject", "cancel"];
    return [];
  };

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Purchase Requisitions</h1>
        <p className="text-sm text-stone-500">Requests for replenishment with recorded approval decisions.</p>
      </div>

      <form
        className="grid gap-3 rounded-2xl border border-stone-200 bg-white p-4 shadow-sm md:grid-cols-5"
        onSubmit={handleSubmit((values) => {
          createRequisition.mutate(
            {
              warehouse: values.warehouse,
              justification: values.justification,
              items: [{ variant: values.variant, quantity: values.quantity }],
            },
            { onSuccess: () => reset() }
          );
        })}
      >
        <select {...register("warehouse")} className={inputClass}>
          <option value="">Warehouse…</option>
          {warehouses.data?.results.map((item) => (
            <option key={item.id} value={item.id}>{item.name}</option>
          ))}
        </select>
        <select {...register("variant")} className={inputClass}>
          <option value="">Variant…</option>
          {variants.data?.map((item) => (
            <option key={item.id} value={item.id}>{item.sku}</option>
          ))}
        </select>
        <input {...register("quantity")} placeholder="Quantity" className={inputClass} />
        <input {...register("justification")} placeholder="Justification" className={inputClass} />
        <button type="submit" className="btn-primary">Create requisition</button>
        {(errors.warehouse || errors.variant || errors.quantity || errors.justification) && (
          <p className="text-sm text-rose-700 md:col-span-5">Check the form fields.</p>
        )}
        {createRequisition.isError && (
          <p className="text-sm text-rose-700 md:col-span-5">Could not create requisition.</p>
        )}
      </form>

      {requisitions.isPending && <p>Loading requisitions…</p>}
      {requisitions.isSuccess && requisitions.data.results.length === 0 && (
        <p className="text-stone-500">No requisitions yet.</p>
      )}
      <div className="space-y-3">
        {requisitions.data?.results.map((requisition) => (
          <article key={requisition.id} className="card flex items-center justify-between p-4">
            <div>
              <h2 className="font-medium">{requisition.number}</h2>
              <p className="text-xs text-stone-500">
                {requisition.justification} · {requisition.items.length} item(s) · {requisition.requested_by_email}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="badge">{requisition.status}</span>
              {actionsFor(requisition.status).map((name) => (
                <button
                  key={name}
                  type="button"
                  className="btn-secondary"
                  onClick={() => action.mutate({ id: requisition.id, action: name })}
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
