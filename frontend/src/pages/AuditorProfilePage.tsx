import { useState } from "react";
import { RotateCcw, Settings, SlidersHorizontal, UserCheck, Users } from "lucide-react";
import {
  AUDITOR_PROFILES,
  type AuditorProfileId,
  type FontScale,
  useAuditorProfileStore,
} from "@/core/domain/useAuditorProfileStore";
import { useAuditDataStore } from "@/core/domain/useAuditDataStore";
import { useToastStore } from "@/core/domain/useToastStore";
import { Button, Card, DensitySwitch, PageHeader } from "@/shared/ui";

const SCALES: FontScale[] = [90, 100, 110, 125];
type SettingsTab = "perfil" | "acessibilidade";

function SettingSwitch({
  checked,
  onChange,
  label,
  hint,
}: {
  checked: boolean;
  onChange: () => void;
  label: string;
  hint: string;
}) {
  return (
    <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 flex items-center justify-between gap-4">
      <div className="min-w-0">
        <div className="text-xs font-bold text-slate-900 dark:text-white">{label}</div>
        <div className="text-[11px] text-slate-500 dark:text-slate-400 leading-snug">{hint}</div>
      </div>
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        aria-label={label}
        onClick={onChange}
        className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors ${
          checked ? "bg-slate-900 dark:bg-white" : "bg-slate-300 dark:bg-slate-700"
        }`}
      >
        <span
          aria-hidden="true"
          className={`pointer-events-none inline-block h-4 w-4 transform rounded-full shadow-sm transition-transform ${
            checked
              ? "translate-x-4 bg-white dark:bg-slate-950"
              : "translate-x-0 bg-white dark:bg-slate-200"
          }`}
        />
      </button>
    </div>
  );
}

export function AuditorProfilePage() {
  const {
    profileId,
    customName,
    customAgency,
    customEmail,
    density,
    fontScale,
    highContrast,
    reducedMotion,
    relaxedReading,
    setProfile,
    updateProfileDetails,
    setDensity,
    setFontScale,
    toggleHighContrast,
    toggleReducedMotion,
    toggleRelaxedReading,
    resetAccessibility,
  } = useAuditorProfileStore();
  const { invalidateCache, loadSummary, loadMatrices } = useAuditDataStore();
  const { pushToast } = useToastStore();

  const [tab, setTab] = useState<SettingsTab>("perfil");
  const [name, setName] = useState(customName);
  const [agency, setAgency] = useState(customAgency);
  const [email, setEmail] = useState(customEmail);

  const selectPreset = (id: AuditorProfileId) => {
    setProfile(id);
    const p = AUDITOR_PROFILES[id];
    setName(p.name);
    setAgency(p.agency);
    setEmail(p.email);
  };

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    updateProfileDetails({ name, agency, email });
    pushToast("success", "Dados atualizados para emissão de relatórios.");
  };

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <PageHeader
        icon={<Settings size={20} className="text-slate-700 dark:text-slate-200" />}
        title="Configurações"
        subtitle="Gerencie seu perfil de trabalho, preferências de acessibilidade e dados locais."
        actions={
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              invalidateCache();
              loadSummary(true);
              loadMatrices(true);
              pushToast("info", "Cache local limpo e dados recarregados.");
            }}
          >
            <RotateCcw size={13} />
            <span>Limpar cache local</span>
          </Button>
        }
      />

      <div
        role="tablist"
        aria-label="Seções de configurações"
        className="flex flex-wrap gap-1 border-b border-slate-200 dark:border-slate-800"
      >
        {[
          { id: "perfil" as const, label: "Perfil" },
          { id: "acessibilidade" as const, label: "Opções de Acessibilidade" },
        ].map((item) => {
          const active = tab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => setTab(item.id)}
              className={`-mb-px pb-2.5 pt-1 px-3 border-b-2 text-xs cursor-pointer transition-colors ${
                active
                  ? "border-slate-900 dark:border-white text-slate-950 dark:text-white font-bold"
                  : "border-transparent text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white font-semibold"
              }`}
            >
              {item.label}
            </button>
          );
        })}
      </div>

      {tab === "perfil" && (
        <div role="tabpanel" className="space-y-5">
          <Card className="p-5 space-y-4">
            <h2 className="text-sm font-extrabold text-slate-900 dark:text-white flex items-center gap-2 border-b border-slate-200 dark:border-slate-800 pb-2.5">
              <Users size={16} className="text-slate-700 dark:text-slate-200" />
              <span>Alternar Perfil de Trabalho</span>
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {(Object.keys(AUDITOR_PROFILES) as AuditorProfileId[]).map((id) => {
                const item = AUDITOR_PROFILES[id];
                const active = profileId === id;
                return (
                  <button
                    key={id}
                    type="button"
                    onClick={() => selectPreset(id)}
                    className={`p-4 rounded-xl border text-left space-y-1.5 cursor-pointer transition-colors ${
                      active
                        ? "border-slate-900 bg-slate-50 dark:border-white dark:bg-slate-800/70 ring-1 ring-slate-900/10 dark:ring-white/10"
                        : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800/50"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-extrabold text-slate-900 dark:text-white">{item.name}</span>
                      {active && (
                        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full bg-slate-900 text-white dark:bg-white dark:text-slate-950 text-[10px] font-bold shrink-0">
                          <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-emerald-400 dark:bg-emerald-600" />
                          <span>Ativo</span>
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] font-semibold text-slate-600 dark:text-slate-300">{item.role}</div>
                    <div className="text-[11px] text-slate-600 dark:text-slate-400 leading-relaxed">
                      {item.focusDescription}
                    </div>
                  </button>
                );
              })}
            </div>
          </Card>

          <Card className="p-5 space-y-4">
            <h2 className="text-sm font-extrabold text-slate-900 dark:text-white flex items-center gap-2 border-b border-slate-200 dark:border-slate-800 pb-2.5">
              <UserCheck size={16} className="text-slate-700 dark:text-slate-200" />
              <span>Dados para Relatórios</span>
            </h2>

            <form onSubmit={handleSave} className="space-y-3.5 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
                <label className="space-y-1 block">
                  <span className="font-bold text-slate-800 dark:text-slate-200">Nome completo</span>
                  <input
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Ex.: Dra. Carla Mendonça Ribeiro"
                    className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400"
                  />
                </label>

                <label className="space-y-1 block">
                  <span className="font-bold text-slate-800 dark:text-slate-200">Órgão / Cargo institucional</span>
                  <input
                    value={agency}
                    onChange={(e) => setAgency(e.target.value)}
                    placeholder="Ex.: CGU — Auditora Federal de Finanças e Controle"
                    className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400"
                  />
                  <span className="block text-[11px] text-slate-500 dark:text-slate-400">
                    Exibido na assinatura institucional dos laudos e documentos exportados.
                  </span>
                </label>
              </div>

              <label className="space-y-1 block">
                <span className="font-bold text-slate-800 dark:text-slate-200">E-mail para alertas</span>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Ex.: auditor@orgao.gov.br"
                  className="w-full h-9 px-3 rounded-md border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100 placeholder:text-slate-400"
                />
              </label>

              <Button type="submit">Salvar perfil</Button>
            </form>
          </Card>
        </div>
      )}

      {tab === "acessibilidade" && (
        <div role="tabpanel" className="space-y-5">
          <Card className="p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-2.5">
              <h2 className="text-sm font-extrabold text-slate-900 dark:text-white flex items-center gap-2">
                <SlidersHorizontal size={16} className="text-slate-700 dark:text-slate-200" />
                <span>Opções de Acessibilidade</span>
              </h2>
              <Button size="sm" variant="ghost" onClick={resetAccessibility}>
                Restaurar padrão
              </Button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 space-y-2.5">
                <div>
                  <div className="font-bold text-slate-900 dark:text-white">
                    Escala da interface ({fontScale}%)
                  </div>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400">
                    Ajusta proporcionalmente textos, tabelas e espaçamentos em toda a plataforma.
                  </p>
                </div>
                <div className="grid grid-cols-4 gap-2 pt-0.5">
                  {SCALES.map((s) => (
                    <button
                      key={s}
                      type="button"
                      onClick={() => setFontScale(s)}
                      className={`h-8 rounded-md border font-mono text-xs font-bold cursor-pointer transition-colors ${
                        fontScale === s
                          ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
                          : "border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950 text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800"
                      }`}
                    >
                      {s}%
                    </button>
                  ))}
                </div>
              </div>

              <div className="p-3.5 rounded-lg border border-slate-200 dark:border-slate-700 flex flex-col justify-between gap-2.5">
                <div>
                  <div className="font-bold text-slate-900 dark:text-white">
                    Densidade padrão das tabelas
                  </div>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400">
                    48px oferece leitura mais confortável; 36px exibe mais linhas simultâneas.
                  </p>
                </div>
                <div>
                  <DensitySwitch value={density} onChange={setDensity} />
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <SettingSwitch
                checked={highContrast}
                onChange={() => toggleHighContrast()}
                label="Alto contraste"
                hint="Reforça bordas de colunas, cartões e divisores"
              />
              <SettingSwitch
                checked={relaxedReading}
                onChange={() => toggleRelaxedReading()}
                label="Maior espaçamento de leitura"
                hint="Amplia a entrelinha para pareceres e tabelas"
              />
              <SettingSwitch
                checked={reducedMotion}
                onChange={() => toggleReducedMotion()}
                label="Reduzir animações"
                hint="Transições instantâneas para menor fadiga visual"
              />
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
