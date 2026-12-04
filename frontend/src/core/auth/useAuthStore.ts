import { create } from "zustand";
import { ApiError, apiFetch, getStoredToken, setStoredToken } from "@/core/api/httpClient";

export interface AuthUser {
  id: string;
  email: string;
  created_at: string;
}

interface TokenResponse {
  access_token: string;
  token_type: string;
}

interface AuthState {
  token: string | null;
  user: AuthUser | null;
  loading: boolean;
  error: string | null;
  restored: boolean;
  isAuthenticated: () => boolean;
  login: (email: string, password: string) => Promise<boolean>;
  register: (email: string, password: string, inviteCode: string) => Promise<boolean>;
  enterDemoSession: (email?: string) => void;
  logout: () => void;
  restore: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  token: getStoredToken(),
  user: null,
  loading: false,
  error: null,
  restored: false,

  isAuthenticated: () => get().token !== null,

  login: async (email, password) => {
    set({ loading: true, error: null });
    try {
      const params = new URLSearchParams();
      params.set("username", email);
      params.set("password", password);
      const res = await apiFetch<TokenResponse>("/api/v1/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: params.toString(),
      });
      setStoredToken(res.access_token);
      set({ token: res.access_token, loading: false, restored: true });
      const user = await apiFetch<AuthUser>("/api/v1/auth/me");
      set({ user });
      return true;
    } catch (err) {
      setStoredToken(null);
      const msg =
        err instanceof ApiError && err.status === 401
          ? "Credenciais institucionais inválidas."
          : "Não foi possível autenticar no servidor no momento.";
      set({ token: null, user: null, loading: false, error: msg, restored: true });
      return false;
    }
  },

  register: async (email, password, inviteCode) => {
    set({ loading: true, error: null });
    try {
      await apiFetch("/api/v1/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, password, invite_code: inviteCode }),
      });
      return await get().login(email, password);
    } catch (err) {
      const msg =
        err instanceof ApiError && err.status === 403
          ? "Código de convite institucional inválido."
          : "Falha ao concluir cadastro funcional.";
      set({ loading: false, error: msg });
      return false;
    }
  },

  enterDemoSession: (email = "marcelo.auditor@tcu.gov.br") => {
    const demoToken = "demo-sovereign-session";
    setStoredToken(demoToken);
    set({
      token: demoToken,
      user: { id: "demo-auditor", email, created_at: new Date().toISOString() },
      error: null,
      loading: false,
      restored: true,
    });
  },

  logout: () => {
    setStoredToken(null);
    set({ token: null, user: null, error: null, loading: false, restored: true });
  },

  restore: async () => {
    const token = getStoredToken();
    if (!token) {
      set({ restored: true });
      return;
    }
    if (token === "demo-sovereign-session") {
      set({
        token,
        user: { id: "demo-auditor", email: "marcelo.auditor@tcu.gov.br", created_at: new Date().toISOString() },
        restored: true,
      });
      return;
    }
    try {
      const user = await apiFetch<AuthUser>("/api/v1/auth/me");
      set({ user, restored: true });
    } catch {
      setStoredToken(null);
      set({ token: null, user: null, restored: true });
    }
  },
}));
