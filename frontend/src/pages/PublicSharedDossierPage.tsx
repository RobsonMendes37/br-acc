import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { Download, ShieldCheck } from "lucide-react";
import { exportInvestigationPdf, getSharedInvestigation } from "@/core/api/endpoints";
import type { Investigation } from "@/core/api/types";
import { Button, Card, RiskBadge, StateFeedback } from "@/shared/ui";

export function PublicSharedDossierPage() {
  const { token = "" } = useParams<{ token: string }>();
  const [inv, setInv] = useState<Investigation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (!token) return;
    getSharedInvestigation(token)
      .then(setInv)
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  }, [token]);

  if (loading) return <div className="max-w-4xl mx-auto p-8"><StateFeedback state="loading" /></div>;
  if (error || !inv) {
    return (
      <div className="max-w-4xl mx-auto p-8">
        <StateFeedback state="error" title="Link público expirado ou inválido" />
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-5">
      <Card className="p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 text-xs font-bold text-sky-700">
              <ShieldCheck size={15} />
              <span>Modo Somente Leitura • MPF / Procuradoria / Banca</span>
            </div>
            <h1 className="text-2xl font-extrabold text-slate-900">{inv.title}</h1>
          </div>
          <div className="flex items-center gap-2">
            <RiskBadge level="limpo">Encaminhado para TCE</RiskBadge>
            <Button
              size="sm"
              onClick={async () => {
                const blob = await exportInvestigationPdf(inv.id, "pt");
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = `${inv.title}.pdf`;
                a.click();
                URL.revokeObjectURL(url);
              }}
            >
              <Download size={13} />
              <span>Baixar cópia em PDF</span>
            </Button>
          </div>
        </div>

        <p className="text-sm text-slate-700 leading-relaxed">{inv.description}</p>

        <div className="space-y-2 pt-2">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
            Entidades e Achados Consolidados ({inv.entity_ids.length})
          </h2>
          {inv.entity_ids.map((eid) => (
            <div key={eid} className="p-3 rounded-md border border-slate-300 bg-slate-50 font-mono text-xs font-bold">
              {eid}
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
