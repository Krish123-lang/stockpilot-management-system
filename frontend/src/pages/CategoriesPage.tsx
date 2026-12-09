import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useCategories, useCreateCategory } from "../hooks/useCatalog";

const schema = z.object({
  name: z.string().min(2, "Enter a category name"),
  code: z.string().min(2, "Enter a short unique code"),
});

type FormValues = z.infer<typeof schema>;

export function CategoriesPage() {
  const categories = useCategories();
  const createCategory = useCreateCategory();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Categories</h1>
        <p className="text-sm text-stone-500">
          Groups for your products, e.g. Electronics, Furniture, Office Supplies.
        </p>
      </div>

      <form
        className="card flex flex-wrap items-end gap-3 p-4"
        onSubmit={handleSubmit((values) =>
          createCategory.mutate(values, { onSuccess: () => reset() })
        )}
      >
        <label className="flex flex-col gap-1 text-sm">
          <span className="text-stone-600">Category name</span>
          <input className="input-field" placeholder="e.g. Furniture" {...register("name")} />
        </label>
        <label className="flex flex-col gap-1 text-sm">
          <span className="text-stone-600">Short code</span>
          <input className="input-field" placeholder="e.g. FURN" {...register("code")} />
        </label>
        <button type="submit" className="btn-primary">Add category</button>
        {(errors.name || errors.code) && (
          <p className="text-sm text-rose-700">Please fill in both fields.</p>
        )}
        {createCategory.isSuccess && (
          <p className="text-sm text-emerald-700">Category added. It now appears in the product form.</p>
        )}
        {createCategory.isError && (
          <p className="text-sm text-rose-700">Could not add category — the code may already be used.</p>
        )}
      </form>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {categories.data?.results.map((category) => (
          <article key={category.id} className="card p-4">
            <h2 className="font-medium">{category.name}</h2>
            <p className="text-xs text-stone-500">Code: {category.code}</p>
          </article>
        ))}
        {categories.isSuccess && categories.data.results.length === 0 && (
          <p className="text-stone-500">No categories yet. Add one above.</p>
        )}
      </div>
    </section>
  );
}
