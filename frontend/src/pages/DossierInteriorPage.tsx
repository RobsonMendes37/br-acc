import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router";
import { ArrowLeft, Download, Plus, Share2, Tag as TagIcon, Trash2 } from "lucide-react";
import {
  createAnnotation,
  createTag,
  deleteAnnotation,
  deleteInvestigation,
  deleteTag,
  exportInvestigationJson,
  exportInvestigationPdf,
  generateShareLink,
  getInvestigation,
  listAnnotations,
  listTags,
  updateInvestigation,
} from "@/core/api/endpoints";
import type { Annotation, Investigation, Tag } from "@/core/api/types";
import { useToastStore } from "@/core/domain/useToastStore";
import { Button, Card, SafeConfirmModal, StateFeedback } from "@/shared/ui";

export function DossierInteriorPage() {
  const { investigationId = "" } = useParams<{ investigationId: string }>();
  const navigate = useNavigate();
  const { pushToast } = useToastStore();

  const [inv, setInv] = useState<Investigation | null>(null);
  const [annotations, setAnnotations] = useState<Annotation[]>([]);
  const [tags, setTags] = useState<Tag[]>([]);
  const [loading, setLoading] = useState(true);
  const [noteInput, setNoteInput] = useState("");
  const [tagInput, setTagInput] = useState("");
  const [confirmDelete, setConfirmDelete] = useState(false);

  useEffect(() => {
    if (!investigationId) return;
    setLoading(true);
    Promise.allSettled([
      getInvestigation(investigationId),
      listAnnotations(investigationId),
      listTags(investigationId),
    ]).then(([iRes, aRes, tRes]) => {
      if (iRes.status === "fulfilled") setInv(iRes.value);
      if (aRes.status === "fulfilled") setAnnotations(aRes.value);
      if (tRes.status === "fulfilled") setTags(tRes.value);
      setLoading(false);
    });
  }, [investigationId]);

  if (loading) return <div className="w-full px-4 sm:px-6 py-5 sm:py-6"><StateFeedback state="loading" /></div>;
  if (!inv) {
    return (
      <div className="w-full px-4 sm:px-6 py-5 sm:py-6">
        <StateFeedback state="error" title="Dossiê não encontrado" onRetry={() => navigate("/app/investigations")} />
      </div>
    );
  }

  const downloadBlob = (blob: Blob, name: string) => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="w-full px-4 sm:px-6 py-5 sm:py-6 space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => navigate("/app/investigations")}
          className="text-xs font-bold text-slate-600 hover:text-sky-700 inline-flex items-center gap-1 cursor-pointer"
        >
          <ArrowLeft size={14} />
          <span>Voltar ao Quadro Kanban</span>
        </button>

        <div className="flex flex-wrap gap-2">
          <Button
            size="sm"
            variant="outline"
            onClick={async () => {
              const res = await generateShareLink(inv.id);
              navigate(`/shared/${encodeURIComponent(res.share_token)}`);
            }}
          >
            <Share2 size={13} />
            <span>Compartilhar Público</span>
          </Button>
          <Button
            size="sm"
            variant="outline"
            onClick={async () => downloadBlob(await exportInvestigationJson(inv.id), `${inv.title}.json`)}
          >
            <span>JSON</span>
          </Button>
          <Button
            size="sm"
            onClick={async () => downloadBlob(await exportInvestigationPdf(inv.id, "pt"), `${inv.title}.pdf`)}
          >
            <Download size={13} />
            <span>Gerar PDF TCE</span>
          </Button>
          <Button size="sm" variant="danger" onClick={() => setConfirmDelete(true)}>
            <Trash2 size={13} />
            <span>Excluir</span>
          </Button>
        </div>
      </div>

      <Card className="p-5 space-y-3">
        <input
          defaultValue={inv.title}
          onBlur={(e) => updateInvestigation(inv.id, { title: e.target.value }).catch(() => {})}
          className="w-full text-xl font-extrabold text-slate-900 dark:text-white bg-transparent border-b border-transparent focus:border-sky-600 focus:outline-none"
        />
        <textarea
          rows={3}
          defaultValue={inv.description}
          onBlur={(e) => updateInvestigation(inv.id, { description: e.target.value }).catch(() => {})}
          className="w-full p-2.5 rounded-md border border-slate-300 bg-slate-50 dark:bg-slate-950 text-xs"
        />

        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-200">
          <TagIcon size={13} className="text-slate-500" />
          {tags.map((t) => (
            <span
              key={t.id}
              className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full border border-slate-300 bg-white text-xs font-semibold"
            >
              <span>#{t.name}</span>
              <button
                type="button"
                onClick={async () => {
                  await deleteTag(inv.id, t.id);
                  setTags((prev) => prev.filter((x) => x.id !== t.id));
                }}
                className="text-slate-400 hover:text-red-600 cursor-pointer"
              >
                ×
              </button>
            </span>
          ))}
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              if (!tagInput.trim()) return;
              const created = await createTag(inv.id, tagInput.trim(), "#0284c7");
              setTags((prev) => [...prev, created]);
              setTagInput("");
            }}
            className="inline-flex gap-1"
          >
            <input
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              placeholder="+ Tag pericial"
              className="h-7 px-2 rounded border border-slate-300 text-xs w-32"
            />
          </form>
        </div>
      </Card>

      <Card className="p-5 space-y-3">
        <h2 className="text-sm font-extrabold">Anotações Técnicas & Diligências ({annotations.length})</h2>
        <div className="flex gap-2">
          <input
            value={noteInput}
            onChange={(e) => setNoteInput(e.target.value)}
            placeholder="Registrar diligência, análise de nota fiscal ou achado de auditoria..."
            className="flex-1 h-9 px-3 rounded-md border border-slate-300 bg-white text-xs"
          />
          <Button
            onClick={async () => {
              if (!noteInput.trim()) return;
              const target = inv.entity_ids[0] ?? inv.id;
              const created = await createAnnotation(inv.id, target, noteInput.trim());
              setAnnotations((prev) => [...prev, created]);
              setNoteInput("");
              pushToast("success", "Nota adicionada ao dossiê.");
            }}
          >
            <Plus size={13} />
            <span>Adicionar</span>
          </Button>
        </div>

        <div className="space-y-2">
          {annotations.map((a) => (
            <div key={a.id} className="p-3 rounded-md border border-slate-300 bg-slate-50 flex justify-between gap-3 text-xs">
              <span>{a.text}</span>
              <button
                type="button"
                onClick={async () => {
                  await deleteAnnotation(inv.id, a.id);
                  setAnnotations((prev) => prev.filter((x) => x.id !== a.id));
                }}
                className="text-red-600 font-bold cursor-pointer shrink-0"
              >
                Remover
              </button>
            </div>
          ))}
        </div>
      </Card>

      <SafeConfirmModal
        open={confirmDelete}
        onClose={() => setConfirmDelete(false)}
        onConfirm={async () => {
          await deleteInvestigation(inv.id);
          pushToast("info", "Dossiê excluído.");
          navigate("/app/investigations");
        }}
        title="Confirmar Exclusão de Dossiê Formal"
        description={`Deseja excluir permanentemente "${inv.title}" e suas anotações vinculadas?`}
      />
    </div>
  );
}
