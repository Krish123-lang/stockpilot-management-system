import { Navigate, Outlet } from "react-router-dom";

import { useSessionReady } from "../hooks/useSessionReady";
import { hasAccessToken } from "../lib/apiClient";

export function ProtectedRoute() {
  const ready = useSessionReady();

  if (!ready) {
    return <p className="p-6 text-sm text-stone-500">Restoring session…</p>;
  }
  if (!hasAccessToken()) {
    return <Navigate to="/login" replace />;
  }
  return <Outlet />;
}


