import { useSyncExternalStore } from "react";

import { isSessionReady, subscribeSession } from "../lib/session";

export function useSessionReady(): boolean {
  return useSyncExternalStore(subscribeSession, isSessionReady, isSessionReady);
}
