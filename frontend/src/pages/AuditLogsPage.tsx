import { useAuditLogs } from "../hooks/useCatalog";

export function AuditLogsPage() {
  const logs = useAuditLogs();

  return (
    <section className="space-y-4">
      <div>
        <h1 className="text-2xl font-semibold">Audit Logs</h1>
        <p className="text-sm text-stone-500">Append-only record of sensitive actions.</p>
      </div>
      <div className="overflow-x-auto rounded-2xl border border-stone-200 bg-white shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-stone-100 text-left">
            <tr>
              <th className="p-2">When</th>
              <th className="p-2">Action</th>
              <th className="p-2">Resource</th>
              <th className="p-2">Actor</th>
              <th className="p-2">Correlation</th>
            </tr>
          </thead>
          <tbody>
            {logs.data?.map((log) => (
              <tr key={log.id} className="border-t border-stone-200">
                <td className="p-2">{new Date(log.created_at).toLocaleString()}</td>
                <td className="p-2"><span className="badge">{log.action}</span></td>
                <td className="p-2">{log.resource_type}</td>
                <td className="p-2">{log.actor_email ?? "system"}</td>
                <td className="p-2 text-xs text-stone-500">{log.correlation_id.slice(0, 8)}</td>
              </tr>
            ))}
            {logs.isSuccess && logs.data.length === 0 && (
              <tr><td colSpan={5} className="p-4 text-center text-stone-500">No audit events yet.</td></tr>
            )}
          </tbody>
        </table>
      </div>
      {logs.isPending && <p>Loading audit logs…</p>}
    </section>
  );
}
