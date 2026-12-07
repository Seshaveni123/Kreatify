import React, { createContext, useContext, useEffect, useState } from "react";
import {
  apiRequest,
  clearStoredTokens,
  getStoredTokens,
  setActiveWorkspaceId,
  setStoredTokens,
} from "./api";

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_email_verified: boolean;
  mfa_enabled: boolean;
}

export interface WorkspaceInfo {
  id: string;
  name: string;
  slug: string;
  workspace_type: string;
  currency: string;
  industry: string;
  role: string;
}

interface AuthContextValue {
  user: UserProfile | null;
  workspaces: WorkspaceInfo[];
  activeWorkspace: WorkspaceInfo | null;
  loading: boolean;
  login: (email: string, password: string, otp_code?: string) => Promise<void>;
  register: (payload: {
    email: string;
    full_name: string;
    password: string;
    role: string;
    workspace_name?: string;
  }) => Promise<{ verification_token?: string }>;
  logout: () => Promise<void>;
  switchWorkspace: (workspaceId: string) => void;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [workspaces, setWorkspaces] = useState<WorkspaceInfo[]>([]);
  const [activeWorkspace, setActiveWorkspace] = useState<WorkspaceInfo | null>(null);
  const [loading, setLoading] = useState(true);

  const syncWorkspaceSelection = (wsList: WorkspaceInfo[]) => {
    const storedId = getStoredTokens().workspaceId;
    const found = wsList.find((w) => w.id === storedId) || wsList[0] || null;
    setActiveWorkspace(found);
    if (found) setActiveWorkspaceId(found.id);
  };

  const refreshProfile = async () => {
    const { access } = getStoredTokens();
    if (!access) {
      setLoading(false);
      return;
    }
    try {
      const data = await apiRequest<{ user: UserProfile; workspaces: WorkspaceInfo[] }>("/auth/profile/");
      setUser(data.user);
      setWorkspaces(data.workspaces);
      syncWorkspaceSelection(data.workspaces);
    } catch {
      clearStoredTokens();
      setUser(null);
      setWorkspaces([]);
      setActiveWorkspace(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshProfile();
  }, []);

  const login = async (email: string, password: string, otp_code?: string) => {
    const data = await apiRequest<{
      user: UserProfile;
      workspaces: WorkspaceInfo[];
      tokens: { access: string; refresh: string };
    }>("/auth/login/", {
      method: "POST",
      skipAuth: true,
      body: JSON.stringify({ email, password, otp_code }),
    });
    const defaultWs = data.workspaces[0]?.id;
    setStoredTokens(data.tokens.access, data.tokens.refresh, defaultWs);
    setUser(data.user);
    setWorkspaces(data.workspaces);
    syncWorkspaceSelection(data.workspaces);
  };

  const register = async (payload: {
    email: string;
    full_name: string;
    password: string;
    role: string;
    workspace_name?: string;
  }) => {
    const data = await apiRequest<{
      user: UserProfile;
      workspaces: WorkspaceInfo[];
      tokens: { access: string; refresh: string };
      verification_token?: string;
    }>("/auth/register/", {
      method: "POST",
      skipAuth: true,
      body: JSON.stringify(payload),
    });
    const defaultWs = data.workspaces[0]?.id;
    setStoredTokens(data.tokens.access, data.tokens.refresh, defaultWs);
    setUser(data.user);
    setWorkspaces(data.workspaces);
    syncWorkspaceSelection(data.workspaces);
    return { verification_token: data.verification_token };
  };

  const logout = async () => {
    const { refresh } = getStoredTokens();
    try {
      await apiRequest("/auth/logout/", {
        method: "POST",
        body: JSON.stringify({ refresh }),
      });
    } catch {
      // ignore
    }
    clearStoredTokens();
    setUser(null);
    setWorkspaces([]);
    setActiveWorkspace(null);
  };

  const switchWorkspace = (workspaceId: string) => {
    const found = workspaces.find((w) => w.id === workspaceId);
    if (found) {
      setActiveWorkspace(found);
      setActiveWorkspaceId(found.id);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        workspaces,
        activeWorkspace,
        loading,
        login,
        register,
        logout,
        switchWorkspace,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
