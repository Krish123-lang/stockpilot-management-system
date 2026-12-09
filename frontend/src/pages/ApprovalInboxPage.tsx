import {
  usePurchaseOrderAction,
  usePurchaseOrders,
  useRequisitionAction,
  useRequisitions,
} from "../hooks/useCatalog";
import { apiError } from "../lib/errors";

export function ApprovalInboxPage() {
  const requisitions = useRequisitions();
  const orders = usePurchaseOrders();
  const requisitionAction = useRequisitionAction();
  const orderAction = usePurchaseOrderAction();

  const pendingRequisitions = (requisitions.data?.results ?? []).filter(
    (item) => item.status === "submitted"
  );
  const pendingOrders = (orders.data?.results ?? []).filter(
    (item) => item.status === "pending_approval"
  );

  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Approval Inbox</h1>
        <p className="text-sm text-stone-500">Requests awaiting a decision.</p>
      </div>

      <div className="space-y-3">
        <h2 className="font-medium">Requisitions</h2>
        {pendingRequisitions.map((item) => (
          <article key={item.id} className="card flex items-center justify-between p-4">
            <div>
              <p className="font-medium">{item.number}</p>
              <p className="text-xs text-stone-500">{item.justification}</p>
            </div>
            <div className="flex gap-2">
              <button
                type="button"
                className="btn-primary"
                onClick={() => requisitionAction.mutate({ id: item.id, action: "approve" })}
              >
                Approve
              </button>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => requisitionAction.mutate({ id: item.id, action: "reject" })}
              >
                Reject
              </button>
            </div>
          </article>
        ))}
        {pendingRequisitions.length === 0 && <p className="text-stone-500">No pending requisitions.</p>}
      </div>

      <div className="space-y-3">
        <h2 className="font-medium">Purchase orders</h2>
        {pendingOrders.map((item) => (
          <article key={item.id} className="card flex items-center justify-between p-4">
            <div>
              <p className="font-medium">{item.number}</p>
              <p className="text-xs text-stone-500">{item.supplier_name} · {item.grand_total}</p>
            </div>
            <button
              type="button"
              className="btn-primary"
              onClick={() => orderAction.mutate({ id: item.id, action: "approve" })}
            >
              Approve
            </button>
          </article>
        ))}
        {pendingOrders.length === 0 && <p className="text-stone-500">No pending purchase orders.</p>}
      </div>

      {(requisitionAction.isError || orderAction.isError) && (
        <p className="text-sm text-rose-700">
          {apiError(requisitionAction.error ?? orderAction.error)}
        </p>
      )}
    </section>
  );
}
