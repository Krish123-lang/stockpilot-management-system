import { Navigate, Outlet } from "react-router-dom";

import { hasAccessToken } from "../lib/apiClient";

export function ProtectedRoute() {
  if (!hasAccessToken()) {
    return <Navigate to="/login" replace />;
  }
  return <Outlet />;
}
