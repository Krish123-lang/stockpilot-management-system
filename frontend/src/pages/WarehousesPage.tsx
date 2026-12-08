import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useCreateWarehouse, useWarehouses } from "../hooks/useCatalog";

const schema = z.object({
  name: z.string().min(2),
  code: z.string().min(2),
  city: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function WarehousesPage() {
  const warehouses = useWarehouses();
  const createWarehouse = useCreateWarehouse();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Warehouses</h1>
        <p className="text-sm text-stone-500">Each warehouse gets a default storage location.</p>
      </div>

      <form
        className="grid gap-3 rounded border border-stone-200 p-4 md:grid-cols-4"
        onSubmit={handleSubmit((values) =>
          createWarehouse.mutate(values, { onSuccess: () => reset() })
        )}
      >
        <input placeholder="Name" {...register("name")} className="input-field" />
        <input placeholder="Code" {...register("code")} className="input-field" />
        <input placeholder="City" {...register("city")} className="input-field" />
        <button type="submit" disabled={isSubmitting} className="rounded btn-primary">
          Add warehouse
        </button>
        {(errors.name || errors.code) && <p className="text-sm text-red-600 md:col-span-4">Name and code are required.</p>}
        {createWarehouse.isError && <p className="text-sm text-red-600 md:col-span-4">Could not create warehouse.</p>}
      </form>

      {warehouses.isPending && <p>Loading warehouses…</p>}
      {warehouses.isError && <p className="text-red-600">Could not load warehouses.</p>}
      {warehouses.isSuccess && warehouses.data.results.length === 0 && (
        <p className="text-stone-500">No warehouses yet.</p>
      )}
      <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
        {warehouses.data?.results.map((warehouse) => (
          <article key={warehouse.id} className="rounded border border-stone-200 p-4">
            <h2 className="font-medium">{warehouse.name}</h2>
            <p className="text-xs text-stone-500">{warehouse.code} · {warehouse.city || "—"}</p>
            <p className="mt-2 text-sm text-stone-500">
              Locations: {warehouse.locations.map((location) => location.name).join(", ") || "—"}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}


