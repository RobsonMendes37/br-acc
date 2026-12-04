/** Máscara LGPD obrigatória para CPF (***.XXX.XXX-**) preservando CNPJs públicos. */
export function formatCnpjCpf(doc?: unknown): string {
  if (!doc) return "-";
  if (Array.isArray(doc)) {
    return doc.map((d) => formatCnpjCpf(d)).join(", ");
  }
  const str = String(doc).trim();
  if (!str) return "-";
  if (str.includes(",") && str.length > 18) {
    return str
      .split(",")
      .map((s) => formatCnpjCpf(s.trim()))
      .join(", ");
  }
  const digits = str.replace(/\D/g, "");
  if (digits.length === 14) {
    return `${digits.slice(0, 2)}.${digits.slice(2, 5)}.${digits.slice(5, 8)}/${digits.slice(8, 12)}-${digits.slice(12)}`;
  }
  if (digits.length === 11) {
    return `***.${digits.slice(3, 6)}.${digits.slice(6, 9)}-**`;
  }
  return str;
}

export function formatCurrency(val: unknown): string {
  const num = Number(val);
  if (Number.isNaN(num)) return String(val ?? "-");
  return num.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export function formatDatePtBr(val?: string | null): string {
  if (!val) return "-";
  const str = String(val).trim();
  if (/^\d{4}-\d{2}-\d{2}/.test(str)) {
    const [year, month, day] = str.slice(0, 10).split("-");
    return `${day}/${month}/${year}`;
  }
  const d = new Date(str);
  return Number.isNaN(d.getTime()) ? str : d.toLocaleDateString("pt-BR", { timeZone: "UTC" });
}

export function formatPercent(val: unknown, alreadyPercentage = false): string {
  const num = Number(val);
  if (Number.isNaN(num)) return String(val ?? "-");
  const pct = !alreadyPercentage && Math.abs(num) <= 1.0 && num !== 0 ? num * 100 : num;
  return `${pct.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 2 })}%`;
}
