import { Link, Outlet, useLocation } from "react-router";
import { BrandMark } from "@/shared/ui";

export function PublicShell() {
  const location = useLocation();
  const isAuthRoute =
    location.pathname === "/" ||
    location.pathname === "/login" ||
    location.pathname === "/register";

  if (isAuthRoute) {
    return <Outlet />;
  }

  return (
    <div className="min-h-dvh flex flex-col bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      <header className="h-14 px-6 border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 flex items-center justify-between shrink-0">
        <Link to="/login" className="flex items-center gap-2.5 font-bold text-sm text-slate-900 dark:text-white">
          <BrandMark size={30} />
          <span>BR-ACC</span>
        </Link>
        <Link
          to="/login"
          className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-200 transition-colors"
        >
          Entrar no portal
        </Link>
      </header>
      <main className="flex-1 min-h-0 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
}
