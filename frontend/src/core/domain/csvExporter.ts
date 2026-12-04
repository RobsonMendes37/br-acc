import { formatCnpjCpf } from "@/core/security/lgpdMask";

export interface CsvColumnSpec<T> {
  key: string;
  label: string;
  getValue: (row: T) => string | number | null | undefined;
}

export interface CsvExportOptions {
  filename: string;
  delimiter: ";" | ",";
  auditNote?: string;
}

function escapeCsvCell(raw: string | number | null | undefined, delimiter: ";" | ","): string {
  const val = raw === null || raw === undefined ? "" : String(raw);
  const sanitized = /^[=+\-@]/.test(val) ? `'${val}` : val;
  if (sanitized.includes(delimiter) || sanitized.includes('"') || sanitized.includes("\n")) {
    return `"${sanitized.replace(/"/g, '""')}"`;
  }
  return sanitized;
}

export function buildForensicCsv<T>(
  rows: T[],
  columns: CsvColumnSpec<T>[],
  options: CsvExportOptions,
): string {
  const sep = options.delimiter;
  const lines: string[] = [];

  lines.push(`# BR-ACC Audit • Auditoria Forense • Emissao: ${new Date().toISOString()} • LGPD: CPFs Mascarados`);
  if (options.auditNote?.trim()) {
    lines.push(`# Nota Processual: ${options.auditNote.trim().replace(/\r?\n/g, " ")}`);
  }

  lines.push(columns.map((c) => escapeCsvCell(c.label, sep)).join(sep));

  for (const row of rows) {
    lines.push(
      columns
        .map((c) => {
          const val = c.getValue(row);
          if (c.key.includes("cpf") || c.key.includes("cnpj")) {
            return escapeCsvCell(formatCnpjCpf(val), sep);
          }
          return escapeCsvCell(val, sep);
        })
        .join(sep),
    );
  }

  return `\uFEFF${lines.join("\r\n")}`;
}

export function downloadCsvFile(csvContent: string, filename: string): void {
  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  downloadBlobFile(blob, filename);
}

export function downloadBlobFile(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", filename.endsWith(".csv") ? filename : `${filename}.csv`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
