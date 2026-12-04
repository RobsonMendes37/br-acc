import type { ReactNode } from "react";
import { Link } from "react-router";
import { Moon, Sun } from "lucide-react";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { BrandMark } from "@/shared/ui";

export interface AuthCanvasShellProps {
  children: ReactNode;
  maxWidth?: "sm" | "md";
}

export function AuthCanvasShell({ children, maxWidth = "sm" }: AuthCanvasShellProps) {
  const { theme, toggleTheme } = useAuditorProfileStore();

  return (
    <div className="relative min-h-dvh flex flex-col bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 overflow-x-hidden">
      {/* Camada sutil de profundidade */}
      <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_75%_45%_at_50%_-10%,rgba(2,132,199,0.09),transparent)] dark:bg-[radial-gradient(ellipse_75%_45%_at_50%_-10%,rgba(56,189,248,0.12),transparent)]" />
        <div className="absolute inset-0 bg-[linear-gradient(to_right,rgba(15,23,42,0.035)_1px,transparent_1px),linear-gradient(to_bottom,rgba(15,23,42,0.035)_1px,transparent_1px)] dark:bg-[linear-gradient(to_right,rgba(248,250,252,0.04)_1px,transparent_1px),linear-gradient(to_bottom,rgba(248,250,252,0.04)_1px,transparent_1px)] bg-[size:36px_36px] [mask-image:radial-gradient(ellipse_70%_60%_at_50%_35%,#000_25%,transparent_85%)]" />

        {/* Constelação minimalista de grafo em marca d'água periférica */}
        <svg
          className="absolute inset-0 h-full w-full text-slate-900/[0.04] dark:text-sky-300/[0.06]"
          viewBox="0 0 1440 900"
          fill="none"
          preserveAspectRatio="xMidYMid slice"
        >
          <g stroke="currentColor" strokeWidth="1.2">
            <line x1="120" y1="210" x2="260" y2="150" />
            <line x1="260" y1="150" x2="310" y2="300" />
            <line x1="120" y1="210" x2="210" y2="370" />
            <line x1="210" y1="370" x2="310" y2="300" />
            <line x1="180" y1="680" x2="320" y2="590" />

            <line x1="1120" y1="200" x2="1280" y2="140" />
            <line x1="1280" y1="140" x2="1330" y2="320" />
            <line x1="1120" y1="200" x2="1220" y2="360" />
            <line x1="1220" y1="360" x2="1330" y2="320" />
            <line x1="1140" y1="660" x2="1290" y2="580" />
          </g>
          <g fill="currentColor">
            <circle cx="120" cy="210" r="4" />
            <circle cx="260" cy="150" r="5" />
            <circle cx="310" cy="300" r="3.5" />
            <circle cx="210" cy="370" r="4" />
            <circle cx="180" cy="680" r="3.5" />
            <circle cx="320" cy="590" r="4.5" />

            <circle cx="1120" cy="200" r="4" />
            <circle cx="1280" cy="140" r="5" />
            <circle cx="1330" cy="320" r="4" />
            <circle cx="1220" cy="360" r="3.5" />
            <circle cx="1140" cy="660" r="4.5" />
            <circle cx="1290" cy="580" r="3.5" />
          </g>
        </svg>
      </div>

      {/* Controle discreto de tema */}
      <header className="relative z-10 w-full max-w-6xl mx-auto px-5 sm:px-8 pt-5 flex items-center justify-end">
        <button
          type="button"
          onClick={toggleTheme}
          aria-label="Alternar tema"
          title={theme === "dark" ? "Mudar para tema claro" : "Mudar para tema escuro"}
          className="h-8 w-8 rounded-lg border border-slate-200/80 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 backdrop-blur-xs text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white hover:bg-white dark:hover:bg-slate-800 transition-colors inline-flex items-center justify-center cursor-pointer"
        >
          {theme === "dark" ? <Sun size={15} /> : <Moon size={15} />}
        </button>
      </header>

      {/* Palco centralizado */}
      <main className="relative z-10 flex-1 flex flex-col items-center justify-center px-4 py-6 sm:py-10">
        <div className="mb-7 flex flex-col items-center text-center gap-3">
          <Link
            to="/login"
            className="inline-flex items-center justify-center rounded-xl shadow-md shadow-slate-900/10 dark:shadow-black/40 transition-transform hover:scale-[1.03]"
            aria-label="BR-ACC"
          >
            <BrandMark size={44} />
          </Link>
          <div>
            <div className="text-lg font-bold tracking-tight text-slate-900 dark:text-white leading-tight">
              BR-ACC
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Análise de Contratações Públicas
            </p>
          </div>
        </div>

        <div className={`w-full ${maxWidth === "md" ? "max-w-[480px]" : "max-w-[420px]"}`}>
          {children}
        </div>

        <footer className="mt-8 text-center text-[11px] text-slate-400 dark:text-slate-500">
          BR-ACC · Conformidade LGPD
        </footer>
      </main>
    </div>
  );
}
