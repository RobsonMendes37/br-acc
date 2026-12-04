import { useState } from "react";
import { Link, useNavigate } from "react-router";
import { AlertCircle, ArrowRight, ChevronDown, Eye, EyeOff, Loader2 } from "lucide-react";
import { loginSchema } from "@/core/security/validators";
import { useAuthStore } from "@/core/auth/useAuthStore";
import { useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { AuthCanvasShell } from "@/layouts/AuthCanvasShell";

export function PortalLoginPage() {
  const navigate = useNavigate();
  const { login, enterDemoSession, loading, error } = useAuthStore();
  const { setProfile } = useAuditorProfileStore();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [showCredentials, setShowCredentials] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = loginSchema.safeParse({ email, password });
    if (!parsed.success) {
      setFormError(parsed.error.issues[0]?.message ?? "Preencha os dados corretamente.");
      return;
    }
    setFormError(null);
    const ok = await login(email, password);
    if (ok) navigate("/app");
  };

  const enterPlatform = () => {
    setProfile("marcelo-tcu");
    enterDemoSession();
    navigate("/app");
  };

  return (
    <AuthCanvasShell maxWidth="sm">
      <div className="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl shadow-slate-900/[0.06] dark:shadow-black/50 ring-1 ring-slate-900/[0.03] dark:ring-white/[0.04] overflow-hidden">
        <div className="p-7 sm:p-8 space-y-6">
          <div>
            <h1 className="text-xl font-bold tracking-tight text-slate-900 dark:text-white">
              Acessar plataforma
            </h1>
            <p className="mt-1 text-[13px] text-slate-500 dark:text-slate-400">
              Painel de auditoria de contratações públicas.
            </p>
          </div>

          <button
            type="button"
            onClick={enterPlatform}
            className="w-full h-11 rounded-lg bg-slate-900 hover:bg-slate-800 active:bg-slate-950 dark:bg-white dark:hover:bg-slate-100 text-white dark:text-slate-950 text-sm font-semibold shadow-xs transition-all inline-flex items-center justify-center gap-2 cursor-pointer"
          >
            <span>Entrar na plataforma</span>
            <ArrowRight size={15} />
          </button>

          <div className="border-t border-slate-200 dark:border-slate-800 pt-4">
            <button
              type="button"
              onClick={() => setShowCredentials((prev) => !prev)}
              aria-expanded={showCredentials}
              className="w-full inline-flex items-center justify-center gap-1.5 text-[12px] font-medium text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition-colors cursor-pointer"
            >
              Entrar com credencial institucional
              <ChevronDown
                size={14}
                className={`transition-transform ${showCredentials ? "rotate-180" : ""}`}
              />
            </button>
          </div>

          {showCredentials && (
          <>

          <form onSubmit={handleSubmit} noValidate className="space-y-4">
            <div className="space-y-1.5">
              <label
                htmlFor="login-email"
                className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
              >
                E-mail
              </label>
              <input
                id="login-email"
                type="email"
                autoComplete="username"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="nome@orgao.gov.br"
                className="w-full h-11 px-3.5 rounded-lg border border-slate-300/90 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 transition-colors focus:border-slate-900 dark:focus:border-sky-400 focus:outline-none focus:ring-4 focus:ring-slate-900/5 dark:focus:ring-sky-400/15"
              />
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="login-password"
                className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
              >
                Senha
              </label>
              <div className="relative">
                <input
                  id="login-password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full h-11 pl-3.5 pr-11 rounded-lg border border-slate-300/90 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 transition-colors focus:border-slate-900 dark:focus:border-sky-400 focus:outline-none focus:ring-4 focus:ring-slate-900/5 dark:focus:ring-sky-400/15"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? "Ocultar senha" : "Mostrar senha"}
                  className="absolute inset-y-0 right-0 px-3 flex items-center text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 transition-colors cursor-pointer"
                >
                  {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {(formError || error) && (
              <div
                role="alert"
                className="flex items-start gap-2.5 p-3 rounded-lg border border-red-200 dark:border-red-900/60 bg-red-50 dark:bg-red-950/40 text-xs font-medium text-red-700 dark:text-red-300"
              >
                <AlertCircle size={15} className="shrink-0 mt-0.5" />
                <span>{formError ?? error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full h-11 rounded-lg border border-slate-300 dark:border-slate-700 bg-white hover:bg-slate-50 dark:bg-slate-950 dark:hover:bg-slate-800 text-slate-900 dark:text-white text-sm font-semibold shadow-xs transition-all inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <Loader2 size={15} className="animate-spin" />
                  <span>Entrando...</span>
                </>
              ) : (
                <>
                  <span>Entrar</span>
                  <ArrowRight size={15} />
                </>
              )}
            </button>
          </form>

          <div className="pt-1 text-center text-[12px] text-slate-500 dark:text-slate-400">
            Não tem acesso?{" "}
            <Link
              to="/register"
              className="font-semibold text-slate-900 dark:text-white hover:text-sky-700 dark:hover:text-sky-400 underline-offset-4 hover:underline"
            >
              Solicitar credencial
            </Link>
          </div>
          </>
          )}
        </div>
      </div>
    </AuthCanvasShell>
  );
}
