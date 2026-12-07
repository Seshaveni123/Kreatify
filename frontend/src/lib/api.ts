const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api/v1";

const ACCESS_KEY = "mp_access_token";
const REFRESH_KEY = "mp_refresh_token";
const WORKSPACE_KEY = "mp_workspace_id";

export function getStoredTokens() {
  return {
    access: localStorage.getItem(ACCESS_KEY) || "",
    refresh: localStorage.getItem(REFRESH_KEY) || "",
    workspaceId: localStorage.getItem(WORKSPACE_KEY) || "",
  };
}

export function setStoredTokens(access: string, refresh: string, workspaceId?: string) {
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
  if (workspaceId) localStorage.setItem(WORKSPACE_KEY, workspaceId);
}

export function setActiveWorkspaceId(workspaceId: string) {
  localStorage.setItem(WORKSPACE_KEY, workspaceId);
}

export function clearStoredTokens() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
  localStorage.removeItem(WORKSPACE_KEY);
}

async function refreshAccessToken(): Promise<string | null> {
  const { refresh } = getStoredTokens();
  if (!refresh) return null;
  try {
    const res = await fetch(`${API_BASE}/auth/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!res.ok) {
      clearStoredTokens();
      return null;
    }
    const data = await res.json();
    if (data.tokens?.access && data.tokens?.refresh) {
      setStoredTokens(data.tokens.access, data.tokens.refresh);
      return data.tokens.access;
    }
    return null;
  } catch {
    return null;
  }
}

export async function apiRequest<T = any>(
  path: string,
  options: RequestInit & { skipAuth?: boolean; isFormData?: boolean } = {}
): Promise<T> {
  const { skipAuth, isFormData, ...fetchOpts } = options;
  const { access, workspaceId } = getStoredTokens();

  const headers: Record<string, string> = {
    ...(fetchOpts.headers as Record<string, string>),
  };
  if (!isFormData && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }
  if (!skipAuth && access) {
    headers["Authorization"] = `Bearer ${access}`;
  }
  if (!skipAuth && workspaceId) {
    headers["X-Workspace-ID"] = workspaceId;
  }

  let res = await fetch(`${API_BASE}${path}`, { ...fetchOpts, headers });
  if (res.status === 401 && !skipAuth) {
    const newAccess = await refreshAccessToken();
    if (newAccess) {
      headers["Authorization"] = `Bearer ${newAccess}`;
      res = await fetch(`${API_BASE}${path}`, { ...fetchOpts, headers });
    }
  }

  if (res.status === 204) {
    return {} as T;
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    let msg = data.detail;
    if (!msg && typeof data === "object" && data !== null) {
      const firstVal = Object.values(data)[0];
      if (Array.isArray(firstVal) && firstVal.length > 0) {
        msg = String(firstVal[0]);
      } else if (typeof firstVal === "string") {
        msg = firstVal;
      }
    }
    throw new Error(msg || "Request failed. Please check your input and try again.");
  }
  return data as T;
}

export async function downloadProtectedFile(path: string, filename: string) {
  const { access, workspaceId } = getStoredTokens();
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      Authorization: `Bearer ${access}`,
      ...(workspaceId ? { "X-Workspace-ID": workspaceId } : {}),
    },
  });
  if (!res.ok) throw new Error("Failed to download file");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
