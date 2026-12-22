import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { Navigate } from "react-router-dom";

import { api, errorMessage, tokenStore, type User } from "./api";

interface AuthState {
  user: User | null;
  loading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(Boolean(tokenStore.get()));

  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!tokenStore.get()) return;
    api
      .get<User>("/auth/me/")
      .then((res) => setUser(res.data))
      // A bad token (401) is cleared by the interceptor in api.ts. Any other failure is
      // temporary (server restarting, no network), so the session must survive it.
      .catch((err) => {
        if (tokenStore.get()) setError(errorMessage(err));
      })
      .finally(() => setLoading(false));
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const res = await api.post<{ access: string }>("/auth/login/", { email, password });
    tokenStore.set(res.data.access);
    const me = await api.get<User>("/auth/me/");
    setUser(me.data);
    setError(null);
  }, []);

  const logout = useCallback(() => {
    tokenStore.clear();
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, error, login, logout }}>{children}</AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}

export function RequireAuth({ children, adminOnly = false }: { children: ReactNode; adminOnly?: boolean }) {
  const { user, loading, error } = useAuth();
  if (loading) return <div className="page-loading">Yüklənir…</div>;
  if (!user && error) {
    return (
      <div className="page-loading" role="alert">
        <p>{error}</p>
        <button className="btn" onClick={() => window.location.reload()}>
          Yenidən yoxla
        </button>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  if (adminOnly && user.role !== "ADMIN") return <Navigate to="/orders" replace />;
  return <>{children}</>;
}
