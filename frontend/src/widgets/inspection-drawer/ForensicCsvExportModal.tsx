import { useState } from "react";
import { Download, FileSpreadsheet } from "lucide-react";
import { csvExportSchema } from "@/core/security/validators";
import { Button, Modal, RiskBadge } from "@/shared/ui";

export function ForensicCsvExportModal({
  open,
  onClose,
  defaultFilename,
  totalRecords,
  availableColumns,
  onConfirm,
}: {
  open: boolean;
  onClose: () => void;
  defaultFilename: string;
  totalRecords: number;
  availableColumns: Array<{ key: string; label: string }>;
  onConfirm: (opts: { filename: string; delimiter: ";" | ","; selectedKeys: string[]; auditNote: string }) => void;
}) {
  const [filename, setFilename] = useState(defaultFilename);
  const [delimiter, setDelimiter] = useState<";" | ",">(";");
  const [selectedKeys, setSelectedKeys] = useState<string[]>(() => availableColumns.map((c) => c.key));
  const [auditNote, setAuditNote] = useState("Instrução processual — Conferência em matriz analítica");
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = () => {
    const parsed = csvExportSchema.safeParse({ filename, delimiter, auditNote });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? "Configuração inválida.");
      return;
    }
    if (selectedKeys.length === 0) {
      setError("Selecione ao menos uma coluna.");
      return;
    }
    setError(null);
    onConfirm({ filename, delimiter, selectedKeys, auditNote });
    onClose();
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      maxWidth="lg"
      icon={<FileSpreadsheet size={18} className="text-sky-600" />}
      title="Exportar Planilha Pericial (CSV)"
      subtitle={`${totalRecords.toLocaleString("pt-BR")} registros filtrados • Mascaramento LGPD automático`}
      footer={
        <>
          <Button variant="outline" onClick={onClose}>
            Cancelar
          </Button>
          <Button onClick={handleSubmit}>
            <Download size={14} />
            <span>Confirmar Exportação</span>
          </Button>
        </>
      }
    >
      <div className="space-y-4 text-xs">
        <div className="flex items-center justify-between">
          <span className="font-bold uppercase tracking-wider text-slate-600">Colunas Incluídas</span>
          <RiskBadge level="limpo">LGPD Ativo</RiskBadge>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 p-3 rounded-md border border-slate-300 bg-slate-50 dark:bg-slate-950">
          {availableColumns.map((col) => {
            const checked = selectedKeys.includes(col.key);
            return (
              <label key={col.key} className="flex items-center gap-2 cursor-pointer font-medium">
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={() =>
                    setSelectedKeys((prev) =>
                      checked ? prev.filter((k) => k !== col.key) : [...prev, col.key],
                    )
                  }
                />
                <span>{col.label}</span>
              </label>
            );
          })}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <label className="space-y-1 block">
            <span className="font-bold">Nome do arquivo CSV</span>
            <input
              value={filename}
              onChange={(e) => setFilename(e.target.value)}
              className="w-full h-9 px-3 rounded-md border border-slate-300 bg-white dark:bg-slate-950 font-mono"
            />
          </label>
          <label className="space-y-1 block">
            <span className="font-bold">Separador de campos</span>
            <select
              value={delimiter}
              onChange={(e) => setDelimiter(e.target.value as ";" | ",")}
              className="w-full h-9 px-3 rounded-md border border-slate-300 bg-white dark:bg-slate-950 font-semibold"
            >
              <option value=";">Ponto e vírgula ( ; ) — Excel Brasil</option>
              <option value=",">Vírgula ( , ) — Padrão Internacional</option>
            </select>
          </label>
        </div>

        <label className="space-y-1 block">
          <span className="font-bold">Nota de auditoria para instrução processual</span>
          <input
            value={auditNote}
            onChange={(e) => setAuditNote(e.target.value)}
            className="w-full h-9 px-3 rounded-md border border-slate-300 bg-white dark:bg-slate-950"
          />
        </label>

        {error && <div className="p-2 rounded border border-red-300 bg-red-50 text-red-800 font-semibold">{error}</div>}
      </div>
    </Modal>
  );
}
