import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useCreateSupplier, useSuppliers } from "../hooks/useCatalog";

const schema = z.object({
  name: z.string().min(2),
  code: z.string().min(2),
  email: z.email().optional().or(z.literal("")),
  phone: z.string().optional(),
  city: z.string().optional(),
  payment_terms_days: z.string().regex(/^\d+$/, "Whole days").optional().or(z.literal("")),
  lead_time_days: z.string().regex(/^\d+$/, "Whole days").optional().or(z.literal("")),
});

type FormValues = z.infer<typeof schema>;

const inputClass = "rounded border p-2 text-sm dark:bg-slate-900";

export function SuppliersPage() {
  const suppliers = useSuppliers();
  const createSupplier = useCreateSupplier();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Suppliers</h1>
        <p className="text-sm text-slate-500">
          Vendor profiles, payment terms and lead times used by procurement.
        </p>
      </div>

      <form
        className="grid gap-3 rounded border border-slate-200 p-4 md:grid-cols-4 dark:border-slate-800"
        onSubmit={handleSubmit((values) => {
          createSupplier.mutate(
            {
              name: values.name,
              code: values.code,
              email: values.email || undefined,
              phone: values.phone || undefined,
              city: values.city || undefined,
              payment_terms_days: values.payment_terms_days || undefined,
              lead_time_days: values.lead_time_days || undefined,
            },
            { onSuccess: () => reset() }
          );
        })}
      >
        <input placeholder="Name" {...register("name")} className={inputClass} />
        <input placeholder="Code" {...register("code")} className={inputClass} />
        <input placeholder="Email" {...register("email")} className={inputClass} />
        <input placeholder="Phone" {...register("phone")} className={inputClass} />
        <input placeholder="City" {...register("city")} className={inputClass} />
        <input placeholder="Payment terms (days)" {...register("payment_terms_days")} className={inputClass} />
        <input placeholder="Lead time (days)" {...register("lead_time_days")} className={inputClass} />
        <button
          type="submit"
          disabled={isSubmitting}
          className="rounded bg-slate-900 px-3 py-2 text-sm text-white disabled:opacity-50 dark:bg-slate-100 dark:text-slate-900"
        >
          Add supplier
        </button>
        {(errors.name || errors.code) && (
          <p className="text-sm text-red-600 md:col-span-4">Name and code are required.</p>
        )}
        {createSupplier.isError && (
          <p className="text-sm text-red-600 md:col-span-4">Could not create supplier.</p>
        )}
      </form>

      {suppliers.isPending && <p>Loading suppliers…</p>}
      {suppliers.isError && <p className="text-red-600">Could not load suppliers.</p>}
      {suppliers.isSuccess && suppliers.data.results.length === 0 && (
        <p className="text-slate-500">No suppliers yet.</p>
      )}
      <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
        {suppliers.data?.results.map((supplier) => (
          <article key={supplier.id} className="rounded border border-slate-200 p-4 dark:border-slate-800">
            <h2 className="font-medium">{supplier.name}</h2>
            <p className="text-xs text-slate-500">
              {supplier.code} · {supplier.status}
            </p>
            <p className="mt-2 text-sm text-slate-500">
              Terms: {supplier.payment_terms_days} days · Lead time: {supplier.lead_time_days} days
            </p>
            <p className="text-sm text-slate-500">{supplier.email || "—"} {supplier.city || ""}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
