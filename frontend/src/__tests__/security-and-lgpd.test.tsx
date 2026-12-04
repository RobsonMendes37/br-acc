import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { buildForensicCsv } from "@/core/domain/csvExporter";
import { formatCnpjCpf } from "@/core/security/lgpdMask";
import { SafeMarkdown } from "@/core/security/safeMarkdown";
import { loginSchema, registerSchema } from "@/core/security/validators";

describe("Security, LGPD Compliance & Input Validators", () => {
  it("masks 11-digit CPFs per LGPD while keeping 14-digit CNPJs unmasked", () => {
    expect(formatCnpjCpf("12345678901")).toBe("***.456.789-**");
    expect(formatCnpjCpf("12345678000190")).toBe("12.345.678/0001-90");
  });

  it("renders SafeMarkdown safely without dangerouslySetInnerHTML or script execution", () => {
    const { container } = render(
      <SafeMarkdown content={"### Parecer\n- Item **crítico** `CT-01` [CTR-01] (R$ 100.000,00)\n<script>alert(1)</script>"} />,
    );
    expect(screen.getByText("Parecer")).toBeInTheDocument();
    expect(screen.getByText("crítico")).toBeInTheDocument();
    const tag = container.querySelector('[data-evidence-tag="CTR"]');
    expect(tag).not.toBeNull();
    expect(tag).toHaveTextContent("[CTR-01]");
    expect(container.querySelector("script")).toBeNull();
  });

  it("exports CSV with UTF-8 BOM, masked CPF, process note and formula injection protection", () => {
    const csv = buildForensicCsv(
      [{ cpf: "12345678901", empresa: "=CMD|calc" }],
      [
        { key: "cpf_socio", label: "CPF", getValue: (r) => r.cpf },
        { key: "empresa", label: "Empresa", getValue: (r) => r.empresa },
      ],
      { filename: "audit.csv", delimiter: ";", auditNote: "TCU 2026" },
    );

    expect(csv.startsWith("\uFEFF")).toBe(true);
    expect(csv).toContain("Nota Processual: TCU 2026");
    expect(csv).toContain("***.456.789-**");
    expect(csv).toContain("'=CMD|calc");
  });

  it("validates login and register institutional schemas with Zod", () => {
    expect(loginSchema.safeParse({ email: "invalid", password: "12" }).success).toBe(false);
    expect(
      registerSchema.safeParse({
        fullName: "Dra. Carla Ribeiro",
        agency: "CGU",
        badgeId: "AUD-10",
        email: "carla@cgu.gov.br",
        inviteCode: "BRACC-2026",
        password: "StrongPassword123",
        acceptedLgpd: true,
      }).success,
    ).toBe(true);
  });
});
