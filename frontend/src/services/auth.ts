import { apiClient, setAccessToken } from "../lib/apiClient";
import type { Organization } from "../types/catalog";

export interface LoginPayload {
  email: string;
  password: string;
}

export interface LoginResponse {
  access: string;
  user: { id: string; email: string };
  csrfToken: string;
}

export async function login(payload: LoginPayload): Promise<LoginResponse> {
  const { data } = await apiClient.post<LoginResponse>("/api/v1/auth/login", payload);
  setAccessToken(data.access);
  return data;
}

export async function refreshAccessToken(): Promise<string> {
  const { data } = await apiClient.post<{ access: string }>("/api/v1/auth/refresh");
  setAccessToken(data.access);
  return data.access;
}

export interface UserProfile {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
}

export async function getProfile(): Promise<UserProfile> {
  const { data } = await apiClient.get<UserProfile>("/api/v1/auth/profile");
  return data;
}

export async function logout(): Promise<void> {
  await apiClient.post("/api/v1/auth/logout");
}

export async function getOrganizations(): Promise<Organization[]> {
  const { data } = await apiClient.get<Organization[]>("/api/v1/organizations");
  return data;
}
