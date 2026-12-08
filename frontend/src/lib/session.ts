let ready = false;
const listeners = new Set<() => void>();

export function setSessionReady(value: boolean): void {
  ready = value;
  listeners.forEach((listener) => listener());
}

export function isSessionReady(): boolean {
  return ready;
}

export function subscribeSession(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}
