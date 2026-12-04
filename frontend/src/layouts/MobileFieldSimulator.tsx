import { useState } from "react";
import { AlertTriangle, Building2, CheckCircle2, FileText, Search, ShieldAlert, Smartphone, X } from "lucide-react";
import { Button, RiskBadge } from "@/shared/ui";

type MobileScreen = "T00" | "T01" | "T02" | "T03" | "T04" | "T05";

/** Simulador interativo das 6 telas de Fiscalização em Campo (390×844 — Dra. Carla CGU). */
export function MobileFieldSimulator({ onExit }: { onExit: () => void }) {
  const [screen, setScreen] = useState<MobileScreen>("T00");
  const [cnpjQuery, setCnpjQuery] = useState("12.345.678/0001-90");
  const [sheetOpen, setSheetOpen] = useState(true);
  const [fieldNote, setFieldNote] = useState(
    "Foto do canteiro de obras sem placa ou maquinário compatível com os R$ 18,4M empenhados.",
  );
  const [savedNote, setSavedNote] = useState(false);

  return (
    <div className="min-h-full bg-slate-100 dark:bg-slate-950 p-4 sm:p-6 flex flex-col items-center gap-4">
      <div className="w-full max-w-4xl flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-4 py-3">
        <div className="flex items-center gap-2 text-xs font-bold text-slate-800 dark:text-slate-100">
          <Smartphone size={16} className="text-sky-600" />
          <span>Fiscalização em Campo • Viewport Mobile 390×844 (Dra. Carla — CGU/SP)</span>
        </div>
        <Button variant="outline" size="sm" onClick={onExit}>
          <X size={13} />
          <span>Voltar para Visão Desktop</span>
        </Button>
      </div>

      {/* Frame 390x844 */}
      <div className="w-[390px] max-w-full h-[760px] rounded-[28px] border-4 border-slate-800 bg-slate-50 dark:bg-slate-900 shadow-2xl flex flex-col overflow-hidden">
        <div className="px-4 py-2 bg-slate-900 text-white text-[11px] font-mono flex items-center justify-between shrink-0">
          <span>09:41 • 5G Campo • Sincronizado</span>
          <span className="font-bold text-sky-400">Dra. Carla</span>
        </div>

        <div className="flex-1 min-h-0 overflow-y-auto p-4 space-y-3">
          {screen === "T00" && (
            <div className="space-y-3">
              <h2 className="text-base font-extrabold text-slate-900 dark:text-white">
                BR-ACC Audit Campo — Acesso Rápido
              </h2>
              <div className="p-3.5 rounded-lg border border-slate-300 bg-white dark:bg-slate-950 space-y-2.5">
                <label className="block text-[11px] font-bold uppercase text-slate-600">
                  Buscar CNPJ ou Razão Social
                </label>
                <div className="relative flex items-center">
                  <Search size={14} className="absolute left-3 text-slate-400" />
                  <input
                    value={cnpjQuery}
                    onChange={(e) => setCnpjQuery(e.target.value)}
                    className="w-full h-12 pl-9 pr-3 rounded-lg border border-slate-300 font-mono text-xs bg-white text-slate-900"
                  />
                </div>
                <Button size="mobile" className="w-full" onClick={() => setScreen("T03")}>
                  Consultar ficha da empresa (Touch 48px)
                </Button>
              </div>
              <div className="p-3.5 rounded-lg border border-amber-300 bg-amber-50 space-y-1">
                <span className="text-[10px] font-bold uppercase text-amber-800">
                  Obra sob vistoria agendada hoje
                </span>
                <div className="text-xs font-extrabold text-slate-900">
                  CONSTRUTORA ALPHA • CT-45/2024
                </div>
                <div className="font-mono text-xs font-bold text-slate-700">R$ 18.420.000,00</div>
              </div>
            </div>
          )}

          {screen === "T01" && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-extrabold">Central de Riscos em Campo</h2>
                <RiskBadge level="critico">173 alertas</RiskBadge>
              </div>
              <div className="p-3 rounded-lg border border-slate-300 bg-white space-y-2">
                <RiskBadge level="critico">TRILHA-01 • Score 98</RiskBadge>
                <h3 className="text-xs font-bold">Conluio societário em licitações</h3>
                <p className="text-[11px] text-slate-600">
                  38 contratos com sócios e cônjuges disputando o mesmo lote.
                </p>
                <Button size="mobile" className="w-full" onClick={() => setScreen("T02")}>
                  Explorar 38 contratos
                </Button>
              </div>
            </div>
          )}

          {screen === "T02" && (
            <div className="space-y-3">
              <h2 className="text-sm font-extrabold">Matriz • CT-45/2024</h2>
              <div className="p-3 rounded-lg border border-slate-300 bg-white space-y-2">
                <div className="flex justify-between items-center">
                  <span className="font-mono text-xs font-bold">CT-45/2024</span>
                  <RiskBadge level="critico">Risco 94</RiskBadge>
                </div>
                <div className="text-xs font-semibold">CONSTRUTORA ALPHA LTDA • Pref. Rio Claro (SP)</div>
                <div className="font-mono text-sm font-extrabold">R$ 18.420.000,00</div>
              </div>
              {sheetOpen && (
                <div className="p-3.5 rounded-xl border-2 border-sky-600 bg-white space-y-2.5 shadow-lg">
                  <div className="flex items-center justify-between text-xs font-extrabold text-sky-800">
                    <span>Parecer Gemini 3.5 Graph-RAG</span>
                    <button type="button" onClick={() => setSheetOpen(false)} className="text-slate-400">
                      ✕
                    </button>
                  </div>
                  <p className="text-xs text-slate-700 leading-relaxed">
                    Sócio administrador compartilha endereço fiscal e vínculo familiar com a licitante concorrente BETA ENGENHARIA.
                  </p>
                  <div className="grid grid-cols-1 gap-2">
                    <Button size="mobile" variant="outline" onClick={() => setScreen("T03")}>
                      Ver ficha 360º da empresa
                    </Button>
                    <Button size="mobile" onClick={() => setScreen("T05")}>
                      Anexar ao dossiê de campo
                    </Button>
                  </div>
                </div>
              )}
            </div>
          )}

          {screen === "T03" && (
            <div className="space-y-3">
              <div className="p-3.5 rounded-lg border border-slate-300 bg-white space-y-1.5">
                <div className="font-mono text-[11px] text-slate-500">12.345.678/0001-90</div>
                <h2 className="text-sm font-extrabold">CONSTRUTORA ALPHA LTDA</h2>
                <div className="flex flex-wrap gap-1.5">
                  <RiskBadge level="limpo">ATIVA • Capital R$ 50k</RiskBadge>
                  <RiskBadge level="critico">Salto Quântico: +3.637%</RiskBadge>
                </div>
              </div>
              <div className="p-3.5 rounded-lg border border-orange-300 bg-orange-50 space-y-1">
                <div className="text-xs font-bold text-orange-900">◆ Monopsônio Municipal (89,8%)</div>
                <p className="text-xs text-slate-700">Rio Claro/SP: R$ 18,42M em 7 contratos homologados.</p>
              </div>
              <Button size="mobile" className="w-full" onClick={() => setScreen("T04")}>
                Verificar QSA & Sócios (2 alertas)
              </Button>
            </div>
          )}

          {screen === "T04" && (
            <div className="space-y-3">
              <h2 className="text-sm font-extrabold">Sócios QSA (LGPD Ativo)</h2>
              <div className="p-3 rounded-lg border border-slate-300 bg-white space-y-1">
                <div className="text-xs font-bold">Carlos Eduardo Silva (60%)</div>
                <div className="font-mono text-[11px] text-slate-500">CPF: ***.482.918-**</div>
                <RiskBadge level="critico">Sócio em +3 concorrentes</RiskBadge>
              </div>
              <div className="p-3 rounded-lg border border-slate-300 bg-white space-y-1">
                <div className="text-xs font-bold">Mariana Santos Silva (40%)</div>
                <div className="font-mono text-[11px] text-slate-500">CPF: ***.109.838-**</div>
                <RiskBadge level="alto">Cônjuge Servidor SIAPE</RiskBadge>
              </div>
            </div>
          )}

          {screen === "T05" && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-bold">DOSSIE-2026-0042</span>
                <RiskBadge level="atencao">EM INSTRUÇÃO</RiskBadge>
              </div>
              <div className="p-3 rounded-lg border border-slate-300 bg-white space-y-2">
                <label className="block text-[11px] font-bold uppercase text-slate-600">
                  Nota rápida de vistoria in loco
                </label>
                <textarea
                  rows={4}
                  value={fieldNote}
                  onChange={(e) => setFieldNote(e.target.value)}
                  className="w-full p-2.5 rounded-md border border-slate-300 text-xs"
                />
                <Button
                  size="mobile"
                  className="w-full"
                  onClick={() => {
                    setSavedNote(true);
                    setTimeout(() => setSavedNote(false), 2500);
                  }}
                >
                  {savedNote ? (
                    <>
                      <CheckCircle2 size={15} />
                      <span>Nota salva no dossiê!</span>
                    </>
                  ) : (
                    <span>Salvar nota no dossiê</span>
                  )}
                </Button>
              </div>
            </div>
          )}
        </div>

        {/* Bottom Navigation 48px touch targets */}
        <nav className="grid grid-cols-5 border-t border-slate-300 bg-white dark:bg-slate-950 shrink-0">
          {[
            ["T00", "Campo", Search],
            ["T01", "Riscos", ShieldAlert],
            ["T02", "Matriz", FileText],
            ["T03", "360º", Building2],
            ["T05", "Dossiê", AlertTriangle],
          ].map(([id, label, Icon]) => {
            const TabIcon = Icon as typeof Search;
            const active = screen === id || (screen === "T04" && id === "T03");
            return (
              <button
                key={String(id)}
                type="button"
                onClick={() => setScreen(id as MobileScreen)}
                className={`min-h-12 flex flex-col items-center justify-center gap-0.5 text-[10px] font-bold cursor-pointer ${
                  active ? "text-sky-600 bg-sky-50" : "text-slate-600"
                }`}
              >
                <TabIcon size={16} />
                <span>{String(label)}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </div>
  );
}
