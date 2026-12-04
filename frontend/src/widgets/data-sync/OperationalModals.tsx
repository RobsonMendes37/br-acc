import { useState } from "react";
import { BookOpen, RefreshCw } from "lucide-react";
import { Button, Modal } from "@/shared/ui";

export function SnapshotUpdateModal({
  open,
  onClose,
  onConfirm,
}: {
  open: boolean;
  onClose: () => void;
  onConfirm: () => Promise<void>;
}) {
  const [running, setRunning] = useState(false);

  const handleConfirm = async () => {
    setRunning(true);
    try {
      await onConfirm();
      onClose();
    } finally {
      setRunning(false);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="md"
      icon={<RefreshCw size={17} className="text-sky-600" />}
      title="Recalcular as 90 Trilhas de Auditoria?"
      subtitle="Executa as 90 regras analíticas no Neo4j sobre os registros atualizados em segundo plano."
      footer={
        <>
          <Button variant="outline" onClick={onClose} disabled={running}>
            Cancelar
          </Button>
          <Button onClick={handleConfirm} disabled={running}>
            {running ? "Enfileirando recálculo..." : "Confirmar recálculo"}
          </Button>
        </>
      }
    >
      <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
        O reprocessamento recalibra os indicadores consolidados de fornecedores, contratos PNCP e cruzamentos CEIS/CNEP/SIAPE sem interromper sua navegação.
      </p>
    </Modal>
  );
}

export function StudyOverviewModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="xl"
      icon={<BookOpen size={17} className="text-sky-600" />}
      title="Metodologia das 90 Trilhas de Auditoria Forense"
      subtitle="Critérios normativos baseados na Lei nº 14.133/2021, Lei nº 8.666/1993 e Acórdãos do TCU."
      footer={<Button onClick={onClose}>Fechar guia metodológico</Button>}
    >
      <div className="space-y-3 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
        <div className="p-3 rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
          <strong className="text-slate-900 dark:text-white block mb-1">
            1. Prazos e Cronologia • 2. Conluio Societário • 3. Sanções e Sobrepreço
          </strong>
          <p>
            Cada trilha identifica padrões objetivos no grafo de contratações (inversão temporal entre assinatura e edital, sócios em comum entre concorrentes, servidores SIAPE em QSA e contratos com empresas sancionadas no CEIS/CNEP).
          </p>
        </div>
        <div className="p-3 rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-950">
          <strong className="text-slate-900 dark:text-white block mb-1">
            Presunção de Inocência e Natureza Preventiva
          </strong>
          <p>
            Os apontamentos têm caráter técnico preliminar de triagem para subsidiar diligências e Tomada de Contas Especial (TCE), preservando o contraditório e a ampla defesa.
          </p>
        </div>
      </div>
    </Modal>
  );
}
