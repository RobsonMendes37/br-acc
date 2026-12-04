import { useState } from "react";
import { FolderPlus } from "lucide-react";
import { createDossierSchema } from "@/core/security/validators";
import { Button, Modal } from "@/shared/ui";

type DossierPriority = "CRITICA" | "ALTA" | "MEDIA";

const PRIORITY_OPTIONS: Array<{
  value: DossierPriority;
  label: string;
  dotCls: string;
}> = [
  { value: "CRITICA", label: "Crítica", dotCls: "bg-red-600" },
  { value: "ALTA", label: "Alta", dotCls: "bg-orange-500" },
  { value: "MEDIA", label: "Média", dotCls: "bg-amber-500" },
];

export function CreateDossierModal({
  open,
  onClose,
  onCreate,
}: {
  open: boolean;
  onClose: () => void;
  onCreate: (payload: {
    title: string;
    agency: string;
    priority: DossierPriority;
    hypothesis: string;
  }) => Promise<void>;
}) {
  const [title, setTitle] = useState("");
  const [agency, setAgency] = useState("");
  const [priority, setPriority] = useState<DossierPriority>("CRITICA");
  const [hypothesis, setHypothesis] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const handleClose = () => {
    if (busy) return;
    setError(null);
    onClose();
  };

  const submitDossier = async () => {
    const parsed = createDossierSchema.safeParse({ title, agency, priority, hypothesis });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? "Dados inválidos.");
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await onCreate(parsed.data);
      setTitle("");
      setAgency("");
      setPriority("CRITICA");
      setHypothesis("");
      onClose();
    } catch {
      setError("Não foi possível criar o dossiê. Tente novamente.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={handleClose}
      maxWidth="lg"
      icon={<FolderPlus size={18} className="text-slate-700 dark:text-slate-200" />}
      title="Novo Dossiê"
      subtitle="Registre um caso para reunir indícios e acompanhar etapas."
      footer={
        <>
          <Button variant="outline" onClick={handleClose} disabled={busy}>
            Cancelar
          </Button>
          <Button variant="secondary" onClick={() => void submitDossier()} disabled={busy}>
            {busy ? "Criando..." : "Criar dossiê"}
          </Button>
        </>
      }
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void submitDossier();
        }}
        className="space-y-4 text-xs"
      >
        <label className="block space-y-1.5">
          <span className="font-bold text-slate-800 dark:text-slate-200">Título do caso</span>
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Ex.: Operação Fronteira — Transporte Escolar"
            className="w-full h-9 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
          />
        </label>

        <label className="block space-y-1.5">
          <span className="font-bold text-slate-800 dark:text-slate-200">Órgão auditado</span>
          <input
            value={agency}
            onChange={(e) => setAgency(e.target.value)}
            placeholder="Prefeitura Municipal de Rio Claro (SP)"
            className="w-full h-9 px-3 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
          />
        </label>

        <div className="space-y-1.5">
          <span className="block font-bold text-slate-800 dark:text-slate-200">Prioridade</span>
          <div role="group" aria-label="Prioridade" className="grid grid-cols-3 gap-2">
            {PRIORITY_OPTIONS.map((opt) => {
              const active = priority === opt.value;
              return (
                <button
                  key={opt.value}
                  type="button"
                  aria-pressed={active}
                  onClick={() => setPriority(opt.value)}
                  className={`h-9 px-3 rounded-md border text-xs font-semibold inline-flex items-center justify-center gap-2 cursor-pointer transition-colors ${
                    active
                      ? "border-slate-900 bg-slate-900 text-white dark:border-white dark:bg-white dark:text-slate-950"
                      : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800"
                  }`}
                >
                  <span aria-hidden="true" className={`h-2 w-2 rounded-full shrink-0 ${opt.dotCls}`} />
                  <span>{opt.label}</span>
                </button>
              );
            })}
          </div>
        </div>

        <label className="block space-y-1.5">
          <span className="font-bold text-slate-800 dark:text-slate-200">Hipótese inicial</span>
          <textarea
            rows={3}
            value={hypothesis}
            onChange={(e) => setHypothesis(e.target.value)}
            placeholder="Descreva os indícios materiais preliminares..."
            className="w-full p-2.5 rounded-md border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-950 text-slate-900 dark:text-slate-100"
          />
        </label>

        {error && (
          <div
            role="alert"
            className="p-2.5 rounded-md border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-950/50 text-red-700 dark:text-red-300 font-semibold"
          >
            {error}
          </div>
        )}
      </form>
    </Modal>
  );
}
