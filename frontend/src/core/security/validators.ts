import { z } from "zod";

export const loginSchema = z.object({
  email: z.string().email("Informe um e-mail institucional válido."),
  password: z.string().min(4, "Senha deve ter ao menos 4 caracteres."),
});

export const registerSchema = z.object({
  fullName: z.string().min(3, "Informe seu nome completo."),
  agency: z.string().min(2, "Informe o órgão de lotação."),
  badgeId: z.string().min(3, "Informe sua matrícula funcional."),
  email: z.string().email("Informe um e-mail funcional válido (.gov.br)."),
  inviteCode: z.string().min(2, "Código de convite obrigatório."),
  password: z.string().min(8, "A senha deve ter no mínimo 8 caracteres."),
  acceptedLgpd: z.literal(true, {
    error: "É obrigatório declarar ciência da política LGPD.",
  }),
});

export const createDossierSchema = z.object({
  title: z.string().min(4, "Informe o título da operação ou dossiê."),
  agency: z.string().min(3, "Informe o órgão público auditado."),
  priority: z.enum(["CRITICA", "ALTA", "MEDIA"]),
  hypothesis: z.string().min(8, "Descreva a hipótese investigativa inicial."),
});

export const csvExportSchema = z.object({
  filename: z.string().min(3, "Nome do arquivo inválido."),
  delimiter: z.enum([";", ","]),
  auditNote: z.string().max(300, "Nota limitada a 300 caracteres.").optional(),
});
