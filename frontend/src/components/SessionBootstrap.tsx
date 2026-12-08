import { useEffect } from "react";

import { useSessionRestore } from "../hooks/useCatalog";

let attempted = false;

/** Silently restore the in-memory access token from the HttpOnly refresh cookie. */
export function SessionBootstrap() {
  const restore = useSessionRestore();

  useEffect(() => {
    if (attempted) return;
    attempted = true;
    restore.mutate();
  }, [restore]);

  return null;
}


