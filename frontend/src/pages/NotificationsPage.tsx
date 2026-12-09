import {
  useMarkNotificationRead,
  useNotificationPreferences,
  useNotifications,
  useUpdateNotificationPreferences,
} from "../hooks/useCatalog";

const labels: Record<string, string> = {
  low_stock: "Low stock",
  requisition_decision: "Requisition decision",
  purchase_order_status: "PO status",
  goods_received: "Goods received",
  invoice_due: "Invoice due",
};

export function NotificationsPage() {
  const notifications = useNotifications();
  const markRead = useMarkNotificationRead();
  const preferences = useNotificationPreferences();
  const updatePreferences = useUpdateNotificationPreferences();

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Notifications</h1>
        <p className="text-sm text-stone-500">In-app alerts with duplicate suppression.</p>
      </div>

      <div className="card p-4">
        <h2 className="font-medium">Preferences</h2>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {[
            ["low_stock", "Low stock"],
            ["approvals", "Approvals"],
            ["purchase_order_status", "PO status"],
            ["invoice_due", "Invoice due"],
          ].map(([key, label]) => (
            <label key={key} className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                className="h-4 w-4 accent-amber-700"
                checked={Boolean(preferences.data?.[key as keyof typeof preferences.data])}
                onChange={(event) =>
                  updatePreferences.mutate({
                    low_stock: preferences.data?.low_stock ?? true,
                    approvals: preferences.data?.approvals ?? true,
                    purchase_order_status: preferences.data?.purchase_order_status ?? true,
                    invoice_due: preferences.data?.invoice_due ?? true,
                    [key]: event.target.checked,
                  })
                }
              />
              {label}
            </label>
          ))}
        </div>
      </div>

      <div className="space-y-3">
        {notifications.data?.map((item) => (
          <article
            key={item.id}
            className={`card flex items-center justify-between p-4 ${item.is_read ? "opacity-60" : ""}`}
          >
            <div>
              <h2 className="font-medium">{item.title}</h2>
              <p className="text-xs text-stone-500">
                {labels[item.event_type] ?? item.event_type} · {new Date(item.created_at).toLocaleString()}
              </p>
              {item.message && <p className="mt-1 text-sm text-stone-600">{item.message}</p>}
            </div>
            {!item.is_read && (
              <button
                type="button"
                className="btn-secondary"
                onClick={() => markRead.mutate(item.id)}
              >
                Mark read
              </button>
            )}
          </article>
        ))}
        {notifications.isSuccess && notifications.data.length === 0 && (
          <p className="text-stone-500">No notifications yet.</p>
        )}
        {notifications.isPending && <p>Loading notifications…</p>}
      </div>
    </section>
  );
}
