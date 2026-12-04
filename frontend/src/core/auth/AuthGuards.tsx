import type { ReactNode } from "react";
import { Navigate } from "react-router";
import { IS_PUBLIC_MODE } from "@/core/config/runtime";
import { useAuthStore } from "./useAuthStore";

export function RequireAuth({ children }: { children: ReactNode }) {
  const token = useAuthStore((s) => s.token);
  const restored = useAuthStore((s) => s.restored);

  if (IS_PUBLIC_MODE) return <>{children}</>;
  if (!restored) {
    return (
      <div className="h-dvh w-screen flex items-center justify-center bg-slate-50 text-xs font-medium text-slate-600">
        Validando credencial institucional...
      </div>
    );
  }
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export function RedirectIfAuth({ children }: { children: ReactNode }) {
  const token = useAuthStore((s) => s.token);
  if (IS_PUBLIC_MODE || token) return <Navigate to="/app" replace />;
  return <>{children}</>;
}
