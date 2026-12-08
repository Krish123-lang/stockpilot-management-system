import axios from "axios";

let accessToken: string | null = null;
let activeOrganizationId: string | null = null;

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export function hasAccessToken(): boolean {
  return accessToken !== null;
}

export function setActiveOrganization(id: string | null): void {
  activeOrganizationId = id;
}

function readCookie(name: string): string | null {
  const match = document.cookie.match(new RegExp(`(^|; )${name}=([^;]*)`));
  return match ? decodeURIComponent(match[2]) : null;
}

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "",
  headers: { "Content-Type": "application/json" },
  withCredentials: true,
});

apiClient.interceptors.request.use((config) => {
  if (accessToken) {
    config.headers.set("Authorization", `Bearer ${accessToken}`);
  }
  if (activeOrganizationId) {
    config.headers.set("X-Organization-Id", activeOrganizationId);
  }
  if (["post", "put", "patch", "delete"].includes(config.method ?? "")) {
    const csrf = readCookie("csrftoken");
    if (csrf) {
      config.headers.set("X-CSRFToken", csrf);
    }
  }
  return config;
});
