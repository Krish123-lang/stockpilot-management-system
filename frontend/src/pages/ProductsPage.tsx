import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useCategories, useCreateProduct, useProducts } from "../hooks/useCatalog";
import { useDebounce } from "../hooks/useDebounce";

const schema = z.object({
  name: z.string().min(2),
  category: z.string().min(1, "Choose a category"),
  variantName: z.string().min(1),
  costPrice: z.string().regex(/^\d+(\.\d{1,2})?$/, "Use a decimal amount"),
  sellingPrice: z.string().regex(/^\d+(\.\d{1,2})?$/, "Use a decimal amount"),
});

type FormValues = z.infer<typeof schema>;

const money = /^\d+(\.\d{1,2})?$/;

export function ProductsPage() {
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search);
  const products = useProducts(debouncedSearch);
  const categories = useCategories();
  const createProduct = useCreateProduct();
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { costPrice: "0", sellingPrice: "0" },
  });

  return (
    <section className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Products</h1>
          <p className="text-sm text-slate-500">Catalogue with independent variant SKUs.</p>
        </div>
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search products or SKU…"
          className="rounded border border-slate-300 px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
        />
      </div>

      <form
        className="grid gap-3 rounded border border-slate-200 p-4 md:grid-cols-5 dark:border-slate-800"
        onSubmit={handleSubmit((values) => {
          createProduct.mutate(
            {
              name: values.name,
              category: values.category,
              variants: [
                {
                  name: values.variantName,
                  cost_price: money.test(values.costPrice) ? values.costPrice : "0",
                  selling_price: money.test(values.sellingPrice)
                    ? values.sellingPrice
                    : "0",
                },
              ],
            },
            { onSuccess: () => reset() }
          );
        })}
      >
        <input placeholder="Product name" {...register("name")} className="rounded border p-2 text-sm dark:bg-slate-900" />
        <select {...register("category")} className="rounded border p-2 text-sm dark:bg-slate-900">
          <option value="">Category…</option>
          {categories.data?.results.map((category) => (
            <option key={category.id} value={category.id}>{category.name}</option>
          ))}
        </select>
        <input placeholder="Variant" {...register("variantName")} className="rounded border p-2 text-sm dark:bg-slate-900" />
        <input placeholder="Cost" {...register("costPrice")} className="rounded border p-2 text-sm dark:bg-slate-900" />
        <button type="submit" disabled={isSubmitting} className="rounded bg-slate-900 px-3 py-2 text-sm text-white disabled:opacity-50 dark:bg-slate-100 dark:text-slate-900">
          Add product
        </button>
        {(errors.name || errors.category || errors.variantName || errors.costPrice || errors.sellingPrice) && (
          <p className="text-sm text-red-600 md:col-span-5">Check the form fields.</p>
        )}
        {createProduct.isError && <p className="text-sm text-red-600 md:col-span-5">Could not create product.</p>}
      </form>

      {products.isPending && <p>Loading products…</p>}
      {products.isError && <p className="text-red-600">Could not load products.</p>}
      {products.isSuccess && products.data.results.length === 0 && (
        <p className="text-slate-500">No products yet. Create one above.</p>
      )}
      <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
        {products.data?.results.map((product) => (
          <article key={product.id} className="rounded border border-slate-200 p-4 dark:border-slate-800">
            <h2 className="font-medium">{product.name}</h2>
            <p className="text-xs text-slate-500">{product.status}</p>
            <ul className="mt-2 space-y-1 text-sm">
              {product.variants.map((variant) => (
                <li key={variant.id} className="flex justify-between">
                  <span>{variant.name}</span>
                  <code className="text-xs text-slate-500">{variant.sku}</code>
                </li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </section>
  );
}
