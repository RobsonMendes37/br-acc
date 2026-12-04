#!/usr/bin/env python3
"""
Pipeline CGU Validação - Etapa 02: Extração de Entidades e Tipologias Sancionadas com Regex + IA.

Processa os relatórios da CGU para identificar:
1. CNPJs e Razões Sociais sancionadas ou investigadas
2. Natureza da sanção (CEIS, CNEP, Suspensão, Multa)
3. Tipologia fática correspondente (sobrepreço, fraude, aditivos, conluio)
"""

import json
import logging
import os
import re
import subprocess
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("cgu_extractor")

RAW_DIR = Path(__file__).resolve().parents[2] / "api" / "data" / "cgu_reports" / "raw"
OUTPUT_FILE = RAW_DIR.parent / "cgu_extracted_entities.json"

CNPJ_REGEX = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")
CPF_REGEX = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")


def clean_cnpj(raw: str) -> str:
    return "".join(ch for ch in raw if ch.isdigit())


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extrai texto de arquivo PDF usando pdftotext se disponível."""
    if not pdf_path.exists():
        return ""
    try:
        res = subprocess.run(["pdftotext", str(pdf_path), "-"], capture_output=True, text=True, timeout=20)
        if res.returncode == 0:
            return res.stdout
    except Exception as e:
        logger.warning(f"Erro ao executar pdftotext em {pdf_path.name}: {e}")
    return ""


def extract_with_gemini(text_chunk: str, report_metadata: dict) -> list[dict[str, Any]]:
    """Opcional: Utiliza a API do Gemini Flash se GEMINI_API_KEY estiver configurada."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return []

    try:
        import urllib.request
        prompt = f"""Você é um auditor forense da CGU/TCU. Analise o seguinte extrato de relatório de auditoria e extraia todas as empresas e pessoas físicas investigadas ou sancionadas:
Relatório: {report_metadata.get('titulo')}
Órgão: {report_metadata.get('orgao')}
Texto:
{text_chunk[:4000]}

Responda ESTRITAMENTE em formato JSON com o seguinte schema:
[
  {{
    "cnpj": "apenas dígitos ou vazio se não houver",
    "nome_empresa": "razão social da empresa",
    "tipo_sancao": "ex: Declaração de Inidoneidade, Impedimento de Licitar, Multa, Alerta Preventivo",
    "motivo_fatico": "resumo sucinto do apontamento da CGU",
    "metodo_deteccao": "GEMINI_FLASH_EXTRACTION"
  }}
]
"""
        model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text_response = data["candidates"][0]["content"]["parts"][0]["text"]
            items = json.loads(text_response)
            if isinstance(items, list):
                for item in items:
                    item["source_report_id"] = report_metadata.get("id")
                    item["source_report_title"] = report_metadata.get("titulo")
                    item["orgao_origem"] = report_metadata.get("orgao")
                    item["ano"] = report_metadata.get("ano", 2026)
                return items
    except Exception as err:
        logger.warning(f"Extração Gemini falhou para {report_metadata.get('id')}: {err}")
    return []


def extract_entities_from_report(file_path: Path) -> list[dict[str, Any]]:
    entities = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 1. Se já tiver entidades estruturadas no relatório curado
        for emp in data.get("empresas_mencionadas", []):
            cnpj_clean = clean_cnpj(emp.get("cnpj", ""))
            entities.append({
                "source_report_id": data.get("id"),
                "source_report_title": data.get("titulo"),
                "orgao_origem": data.get("orgao"),
                "ano": data.get("ano", 2024),
                "cnpj": cnpj_clean,
                "nome_empresa": emp.get("nome", "").strip(),
                "tipo_sancao": emp.get("sancao", "Sanção Administrativa"),
                "motivo_fatico": emp.get("motivo", "Inconformidade em contratação"),
                "metodo_deteccao": "ESTRUTURADO_CGU",
            })

        # 2. Extração por Regex no sumário/texto
        texto = f"{data.get('titulo', '')} {data.get('sumario', '')}"
        
        # Se houver PDF baixado, extrai texto adicional do PDF
        pdf_local = data.get("pdf_local")
        if pdf_local:
            pdf_path = file_path.parent / pdf_local
            pdf_text = extract_text_from_pdf(pdf_path)
            if pdf_text:
                texto += " " + pdf_text

        cnpjs_encontrados = CNPJ_REGEX.findall(texto)
        for raw_cnpj in cnpjs_encontrados:
            c_clean = clean_cnpj(raw_cnpj)
            if not any(e["cnpj"] == c_clean for e in entities):
                entities.append({
                    "source_report_id": data.get("id"),
                    "source_report_title": data.get("titulo"),
                    "orgao_origem": data.get("orgao"),
                    "ano": data.get("ano", 2026),
                    "cnpj": c_clean,
                    "nome_empresa": "Entidade Citada em Relatório Oficial",
                    "tipo_sancao": "Apontamento e-Aud",
                    "motivo_fatico": (data.get("sumario") or "Identificada em relatório de auditoria da CGU")[:180],
                    "metodo_deteccao": "REGEX_PATTERN",
                })

        # 3. Tenta extração via IA (se configurada)
        if os.environ.get("GEMINI_API_KEY") and len(texto.strip()) > 50:
            ai_entities = extract_with_gemini(texto, data)
            for aie in ai_entities:
                if aie.get("cnpj") and not any(e["cnpj"] == aie["cnpj"] for e in entities):
                    entities.append(aie)

    except Exception as exc:
        logger.error(f"Erro ao processar relatório {file_path.name}: {exc}")

    return entities


def run_extraction() -> None:
    if not RAW_DIR.exists():
        logger.warning(f"Diretório {RAW_DIR} não encontrado. Execute a etapa 01 primeiro.")
        return

    all_extracted = []
    for report_file in RAW_DIR.glob("*.json"):
        items = extract_entities_from_report(report_file)
        all_extracted.extend(items)
        logger.info(f"Processado {report_file.name}: {len(items)} entidades extraídas.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "total_entidades_extraidas": len(all_extracted),
            "entidades": all_extracted,
        }, f, ensure_ascii=False, indent=2)

    logger.info(f"Extração concluída com sucesso. Resultado em: {OUTPUT_FILE} ({len(all_extracted)} entidades).")


if __name__ == "__main__":
    run_extraction()

