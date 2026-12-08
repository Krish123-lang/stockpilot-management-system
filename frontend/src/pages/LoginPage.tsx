import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { useNavigate } from "react-router-dom";
import { z } from "zod";

import { useLogin } from "../hooks/useCatalog";

const schema = z.object({
  email: z.email(),
  password: z.string().min(8),
});

type FormValues = z.infer<typeof schema>;

export function LoginPage() {
  const navigate = useNavigate();
  const mutation = useLogin();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  return (
    <div className="mx-auto mt-20 max-w-sm rounded border border-slate-200 p-6 dark:border-slate-800">
      <h1 className="text-xl font-semibold">Sign in</h1>
      <form
        className="mt-4 space-y-3"
        onSubmit={handleSubmit((values) =>
          mutation.mutate(values, { onSuccess: () => navigate("/") })
        )}
      >
        <div>
          <label className="block text-sm" htmlFor="email">Email</label>
          <input
            id="email"
            type="email"
            className="mt-1 w-full rounded border border-slate-300 p-2 dark:border-slate-700 dark:bg-slate-900"
            {...register("email")}
          />
          {errors.email && <p className="text-sm text-red-600">{errors.email.message}</p>}
        </div>
        <div>
          <label className="block text-sm" htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            className="mt-1 w-full rounded border border-slate-300 p-2 dark:border-slate-700 dark:bg-slate-900"
            {...register("password")}
          />
          {errors.password && (
            <p className="text-sm text-red-600">{errors.password.message}</p>
          )}
        </div>
        {mutation.isError && (
          <p className="text-sm text-red-600">Invalid email or password.</p>
        )}
        <button
          type="submit"
          disabled={isSubmitting}
          className="w-full rounded bg-slate-900 px-3 py-2 text-white disabled:opacity-50 dark:bg-slate-100 dark:text-slate-900"
        >
          {isSubmitting ? "Signing in…" : "Sign in"}
        </button>
      </form>
    </div>
  );
}
