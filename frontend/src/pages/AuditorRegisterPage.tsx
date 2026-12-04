import { useState } from "react";
import { Link, useNavigate } from "react-router";
import { AlertCircle, ArrowLeft, ArrowRight, Eye, EyeOff, Loader2 } from "lucide-react";
import { registerSchema } from "@/core/security/validators";
import { useAuthStore } from "@/core/auth/useAuthStore";
import { AuthCanvasShell } from "@/layouts/AuthCanvasShell";

const INPUT_CLASS =
  "w-full h-10 px-3.5 rounded-lg border border-slate-300/90 dark:border-slate-700 bg-white dark:bg-slate-950 text-sm text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 transition-colors focus:border-slate-900 dark:focus:border-sky-400 focus:outline-none focus:ring-4 focus:ring-slate-900/5 dark:focus:ring-sky-400/15";

export function AuditorRegisterPage() {
  const navigate = useNavigate();
  const { register, loading, error } = useAuthStore();

  const [fullName, setFullName] = useState("Dra. Carla Mendonça Ribeiro");
  const [agency, setAgency] = useState("CGU / Regional SP");
  const [badgeId, setBadgeId] = useState("AUD-2026-8841");
  const [email, setEmail] = useState("");
  const [inviteCode, setInviteCode] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [acceptedLgpd, setAcceptedLgpd] = useState(true);
  const [formError, setFormError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = registerSchema.safeParse({
      fullName,
      agency,
      badgeId,
      email,
      inviteCode,
      password,
      acceptedLgpd,
    });
    if (!parsed.success) {
      setFormError(parsed.error.issues[0]?.message ?? "Verifique os campos.");
      return;
    }
    setFormError(null);
    const ok = await register(email, password, inviteCode);
    if (ok) navigate("/app");
  };

  return (
    <AuthCanvasShell maxWidth="md">
      <div className="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl shadow-slate-900/[0.06] dark:shadow-black/50 ring-1 ring-slate-900/[0.03] dark:ring-white/[0.04] overflow-hidden">
        <div className="p-7 sm:p-8 space-y-5">
          <div>
            <h1 className="text-xl font-bold tracking-tight text-slate-900 dark:text-white">
              Cadastrar credencial de auditor
            </h1>
            <p className="mt-1 text-[13px] text-slate-500 dark:text-slate-400">
              Solicite acesso ao ambiente completo para instaurar dossiês investigativos.
            </p>
          </div>

          <form onSubmit={handleSubmit} noValidate className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div className="space-y-1.5">
                <label
                  htmlFor="reg-fullname"
                  className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
                >
                  Nome completo
                </label>
                <input
                  id="reg-fullname"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className={INPUT_CLASS}
                />
              </div>
              <div className="space-y-1.5">
                <label
                  htmlFor="reg-agency"
                  className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
                >
                  Órgão de lotação
                </label>
                <input
                  id="reg-agency"
                  value={agency}
                  onChange={(e) => setAgency(e.target.value)}
                  className={INPUT_CLASS}
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div className="space-y-1.5">
                <label
                  htmlFor="reg-badge"
                  className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
                >
                  Matrícula funcional
                </label>
                <input
                  id="reg-badge"
                  value={badgeId}
                  onChange={(e) => setBadgeId(e.target.value)}
                  className={`${INPUT_CLASS} font-mono`}
                />
              </div>
              <div className="space-y-1.5">
                <label
                  htmlFor="reg-invite"
                  className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
                >
                  Código de convite
                </label>
                <input
                  id="reg-invite"
                  value={inviteCode}
                  onChange={(e) => setInviteCode(e.target.value)}
                  placeholder="BRACC-TCU-2026"
                  className={`${INPUT_CLASS} font-mono`}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="reg-email"
                className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
              >
                E-mail funcional (.gov.br)
              </label>
              <input
                id="reg-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="carla.ribeiro@cgu.gov.br"
                className={INPUT_CLASS}
              />
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="reg-password"
                className="block text-[13px] font-medium text-slate-700 dark:text-slate-300"
              >
                Definir senha forte
              </label>
              <div className="relative">
                <input
                  id="reg-password"
                  type={showPassword ? "text" : "password"}
                  autoComplete="new-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Mínimo 8 caracteres"
                  className={`${INPUT_CLASS} pr-11`}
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

            <label className="flex items-start gap-2.5 p-3 rounded-lg border border-slate-200/80 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-950/50 cursor-pointer">
              <input
                type="checkbox"
                checked={acceptedLgpd}
                onChange={(e) => setAcceptedLgpd(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-900"
              />
              <span className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
                Declaro ciência da política de sigilo fiscal e mascaramento LGPD.
              </span>
            </label>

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
              className="w-full h-11 rounded-lg bg-slate-900 hover:bg-slate-800 active:bg-slate-950 dark:bg-white dark:hover:bg-slate-100 text-white dark:text-slate-950 text-sm font-semibold shadow-xs transition-all inline-flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <Loader2 size={15} className="animate-spin" />
                  <span>Cadastrando credencial...</span>
                </>
              ) : (
                <>
                  <span>Concluir cadastro e entrar</span>
                  <ArrowRight size={15} />
                </>
              )}
            </button>
          </form>
        </div>

        <div className="border-t border-slate-200/80 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/60 px-7 sm:px-8 py-4 text-center">
          <Link
            to="/login"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white transition-colors"
          >
            <ArrowLeft size={13} />
            <span>Já possuo conta — Voltar ao Login</span>
          </Link>
        </div>
      </div>
    </AuthCanvasShell>
  );
}
