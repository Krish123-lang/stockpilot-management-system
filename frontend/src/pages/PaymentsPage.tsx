import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import {
  useInvoices,
  usePayments,
  useRecordPayment,
} from "../hooks/useCatalog";

const schema = z.object({
  invoice: z.string().min(1),
  amount: z.string().regex(/^\d+(\.\d{1,2})?$/, "Decimal amount"),
  payment_date: z.iso.date(),
  method: z.string().optional(),
  reference: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

export function PaymentsPage() {
  const invoices = useInvoices();
  const payments = usePayments();
  const recordPayment = useRecordPayment();
  const [idempotencyKey, setIdempotencyKey] = useState(() => crypto.randomUUID());
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { payment_date: new Date().toISOString().slice(0, 10) },
  });

  const payableInvoices = (invoices.data?.results ?? []).filter(
    (invoice) => Number(invoice.outstanding) > 0
  );

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Supplier Payments</h1>
        <p className="text-sm text-stone-500">Partial payments with outstanding balance tracking.</p>
      </div>

      <form
        className="grid gap-3 rounded-2xl border border-stone-200 bg-white p-4 shadow-sm md:grid-cols-5"
        onSubmit={handleSubmit((values) => {
          recordPayment.mutate(
            {
              invoice: values.invoice,
              amount: values.amount,
              payment_date: values.payment_date,
              method: values.method || undefined,
              reference: values.reference || undefined,
              idempotency_key: idempotencyKey,
            },
            {
              onSuccess: () => {
                reset();
                setIdempotencyKey(crypto.randomUUID());
              },
            }
          );
        })}
      >
        <select
          {...register("invoice", {
            onChange: () => setIdempotencyKey(crypto.randomUUID()),
          })}
          className="input-field"
        >
          <option value="">Invoice…</option>
          {payableInvoices.map((invoice) => (
            <option key={invoice.id} value={invoice.id}>
              {invoice.number} · {invoice.outstanding}
            </option>
          ))}
        </select>
        <input {...register("amount")} placeholder="Amount" className="input-field" />
        <input {...register("payment_date")} type="date" className="input-field" />
        <input {...register("method")} placeholder="Method" className="input-field" />
        <button type="submit" className="btn-primary">Record payment</button>
        {(errors.invoice || errors.amount || errors.payment_date) && (
          <p className="text-sm text-rose-700 md:col-span-5">Check the form fields.</p>
        )}
        {recordPayment.isError && (
          <p className="text-sm text-rose-700 md:col-span-5">
            Payment failed. It may exceed the outstanding balance.
          </p>
        )}
      </form>

      {payments.isPending && <p>Loading payments…</p>}
      {payments.isSuccess && payments.data.results.length === 0 && (
        <p className="text-stone-500">No payments recorded yet.</p>
      )}
      <div className="space-y-3">
        {payments.data?.results.map((payment) => (
          <article key={payment.id} className="card flex items-center justify-between p-4">
            <div>
              <h2 className="font-medium">{payment.number}</h2>
              <p className="text-xs text-stone-500">
                {payment.invoice_number} · {payment.payment_date} · {payment.method || "—"}
              </p>
            </div>
            <span className="text-sm text-stone-700">{payment.amount}</span>
          </article>
        ))}
      </div>
    </section>
  );
}
