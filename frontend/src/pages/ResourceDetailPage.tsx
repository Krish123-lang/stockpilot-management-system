import { useQuery } from "@tanstack/react-query";

import { apiClient } from "../lib/apiClient";

type RecordValue = string | number | boolean | null | Record<string, unknown> | unknown[];

interface Props {
  title: string;
  endpoint: (id: string) => string;
  id: string;
}

function isNested(value: RecordValue): value is Record<string, unknown> | unknown[] {
  return typeof value === "object" && value !== null;
}

export function ResourceDetailPage({ title, endpoint, id }: Props) {
  const query = useQuery({
    queryKey: [endpoint(id)],
    queryFn: async () => {
      const { data } = await apiClient.get<Record<string, RecordValue>>(endpoint(id));
      return data;
    },
    enabled: Boolean(id),
  });

  return (
    <section className="space-y-4">
      <h1 className="text-2xl font-semibold">{title}</h1>
      {query.isPending && <p>Loading…</p>}
      {query.isError && <p className="text-rose-700">Could not load this record.</p>}
      {query.data && (
        <div className="card divide-y divide-stone-100 p-4">
          {Object.entries(query.data).map(([key, value]) =>
            isNested(value) ? (
              <div key={key} className="py-3">
                <p className="text-xs uppercase tracking-wider text-stone-500">{key}</p>
                <pre className="mt-1 overflow-x-auto rounded bg-stone-50 p-2 text-xs">
                  {JSON.stringify(value, null, 2)}
                </pre>
              </div>
            ) : (
              <div key={key} className="flex justify-between py-3 text-sm">
                <span className="text-stone-500">{key}</span>
                <span>{String(value)}</span>
              </div>
            )
          )}
        </div>
      )}
    </section>
  );
}
