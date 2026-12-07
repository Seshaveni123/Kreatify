import * as SecureStore from "expo-secure-store";

const API_BASE = process.env.EXPO_PUBLIC_API_BASE_URL || "http://10.0.2.2:8000/api/v1";

const ACCESS_KEY = "mp_mobile_access";
const REFRESH_KEY = "mp_mobile_refresh";
const WORKSPACE_KEY = "mp_mobile_workspace";

export async function saveMobileTokens(access: string, refresh: string, workspaceId?: string) {
  await SecureStore.setItemAsync(ACCESS_KEY, access);
  await SecureStore.setItemAsync(REFRESH_KEY, refresh);
  if (workspaceId) {
    await SecureStore.setItemAsync(WORKSPACE_KEY, workspaceId);
  }
}

export async function clearMobileTokens() {
  await SecureStore.deleteItemAsync(ACCESS_KEY);
  await SecureStore.deleteItemAsync(REFRESH_KEY);
  await SecureStore.deleteItemAsync(WORKSPACE_KEY);
}

export async function mobileApi<T = any>(path: string, options: RequestInit = {}): Promise<T> {
  const access = await SecureStore.getItemAsync(ACCESS_KEY);
  const workspaceId = await SecureStore.getItemAsync(WORKSPACE_KEY);
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (access) headers.Authorization = `Bearer ${access}`;
  if (workspaceId) headers["X-Workspace-ID"] = workspaceId;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || "API request failed");
  }
  return data as T;
}
