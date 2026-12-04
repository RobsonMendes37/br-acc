#!/usr/bin/env python3
"""Validador determinístico de citações jurídicas e fontes oficiais do BR-ACC e TCC-2.

Verifica:
1. Ausência de Acórdãos, Súmulas e dispositivos legais banidos/alucinados em todo o código e LaTeX;
2. Que todos os Acórdãos e Súmulas citados constam no registro oficial `verified_legal_registry.json`;
3. Que todas as 90 trilhas do catálogo frontend possuem `legalSources` com URLs `https://` válidas;
4. Que os 108 arquivos Cypher (`92 tcc_*.cypher`, `8 trilhas_futuras/tf_*.cypher`, `8 public_pattern_*.cypher`)
   possuem cabeçalho padronizado com Terminologia Jurídica, Fundamentação Legal, Jurisprudência e Fontes Oficiais;
5. Com `--live-tcu`, valida ao vivo na API pública `pesquisa.apps.tcu.gov.br` todos os Acórdãos e Súmulas do registro.
"""

from __future__ import annotations

import argparse
import glob
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REGISTRY_PATH = ROOT / "br-acc" / "api" / "src" / "bracc" / "data" / "verified_legal_registry.json"

FRONTEND_CATALOG_FILES = [
    ROOT / "br-acc" / "frontend" / "src" / "core" / "domain" / "catalog" / "catalogPart1Categories.ts",
    ROOT / "br-acc" / "frontend" / "src" / "core" / "domain" / "catalog" / "catalogPart2Categories.ts",
]

SCAN_FILES_GLOBS = [
    "br-acc/frontend/src/core/domain/catalog/*.ts",
    "br-acc/frontend/src/core/domain/riskEngine.ts",
    "br-acc/frontend/src/core/domain/trilhasCatalog.ts",
    "br-acc/frontend/src/widgets/trails/LegalBasisModal.tsx",
    "br-acc/api/src/bracc/queries/tcc_*.cypher",
    "br-acc/api/src/bracc/queries/trilhas_futuras/*.cypher",
    "br-acc/api/src/bracc/queries/public_pattern_*.cypher",
    "br-acc/api/src/bracc/services/tcc_diagnostic_service.py",
    "br-acc/api/src/bracc/services/tcc_ai_audit_service.py",
    "br-acc/api/src/bracc/routers/tcc/*.py",
    "TCC_Robson_Acervo_Reservado/RobsonTCC/docs/tcc-2/**/*.tex",
    "TCC_Robson_Acervo_Reservado/RobsonTCC/docs/tcc-2/3-pos-textuais/referencias.bib",
]

ACORDAO_LINE_RE = re.compile(r"Ac[oó]rd[aã]os?[^\n\"};]{0,180}", re.IGNORECASE)
ACORDAO_NUM_RE = re.compile(r"\b([0-9]{1,2}\.?[0-9]{2,3}/[0-9]{4})\b")
SUMULA_REF_RE = re.compile(
    r"S[uú]mulas?\s+(?:Vinculante\s+)?(?:(?:TCU|STF|STJ|\\glslink\{TCU\}\{TCU\})\s+)?(?:n[º°.]*\s*)?([0-9]{1,3})\b",
    re.IGNORECASE,
)


def load_registry() -> dict:
    with REGISTRY_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_citations(registry: dict) -> list[str]:
    errors: list[str] = []
    banned_ac = set(registry["banned_acordaos"])
    allowed_ac_nums = {k.split("-")[0] for k in registry["acordaos"]}
    banned_sum = registry["banned_sumulas"]
    allowed_sum_nums = {v["numero"] for v in registry["sumulas"].values()}
    banned_patterns = [
        (re.compile(p["pattern"], re.IGNORECASE), p["reason"])
        for p in registry["banned_dispositivos_patterns"]
    ]

    files: list[Path] = []
    for pattern in SCAN_FILES_GLOBS:
        files.extend(Path(p) for p in sorted(glob.glob(str(ROOT / pattern), recursive=True)))

    seen_files: set[Path] = set()
    for path in files:
        if path in seen_files or not path.is_file():
            continue
        seen_files.add(path)
        rel = path.relative_to(ROOT)
        text = path.read_text(encoding="utf-8", errors="ignore")

        for lineno, line in enumerate(text.splitlines(), 1):
            for pat, reason in banned_patterns:
                if pat.search(line):
                    errors.append(f"{rel}:{lineno}: Dispositivo incorreto/banido: {reason}")

            for m in ACORDAO_LINE_RE.finditer(line):
                snippet = m.group(0)
                for nm in ACORDAO_NUM_RE.finditer(snippet):
                    prefix = snippet[max(0, nm.start() - 35) : nm.start()]
                    if re.search(
                        r"(?:Lei|LC|IN\s*RFB|Instru[çc][aã]o\s+Normativa|Decreto|Portaria|Resolu[çc][aã]o|DL)\s*(?:[^/\n]{0,25})n[º°]?\s*$",
                        prefix,
                        re.IGNORECASE,
                    ):
                        continue
                    norm = nm.group(1).replace(".", "")
                    if norm == "14133/2021":
                        continue
                    if norm in banned_ac:
                        errors.append(f"{rel}:{lineno}: Acórdão banido '{norm}' citado em: {snippet.strip()[:100]}")
                    elif norm not in allowed_ac_nums:
                        errors.append(f"{rel}:{lineno}: Acórdão não verificado '{norm}' citado em: {snippet.strip()[:100]}")

            for m in SUMULA_REF_RE.finditer(line):
                snippet = m.group(0)
                num = m.group(1)
                if num in banned_sum:
                    errors.append(f"{rel}:{lineno}: Súmula banida nº {num}: {banned_sum[num]}")
                elif num not in allowed_sum_nums:
                    errors.append(f"{rel}:{lineno}: Súmula não verificada nº {num} em: {snippet.strip()[:100]}")

    return errors


def check_frontend_catalog(registry: dict) -> list[str]:
    errors: list[str] = []
    trail_count = 0
    for path in FRONTEND_CATALOG_FILES:
        rel = path.relative_to(ROOT)
        txt = path.read_text(encoding="utf-8")
        for m in re.finditer(r"\{\s*id:\s*\"([^\"]+)\"(.*?)\n  \},", txt, re.S):
            trail_count += 1
            tid = m.group(1)
            body = m.group(2)
            if "legalSources:" not in body:
                errors.append(f"{rel}: Trilha '{tid}' sem campo obrigatório `legalSources`.")
                continue
            ls_match = re.search(r"legalSources:\s*\[(.*?)\]", body, re.S)
            if not ls_match:
                errors.append(f"{rel}: Trilha '{tid}' com `legalSources` malformado.")
                continue
            urls = re.findall(r'url:\s*"(https://[^"]+)"', ls_match.group(1))
            if not urls:
                errors.append(f"{rel}: Trilha '{tid}' sem nenhuma URL `https://` em `legalSources`.")
    if trail_count != 90:
        errors.append(f"Esperadas 90 trilhas no catálogo frontend, encontradas {trail_count}.")
    return errors


def check_cypher_headers() -> list[str]:
    errors: list[str] = []
    cypher_files = sorted(
        glob.glob(str(ROOT / "br-acc/api/src/bracc/queries/tcc_*.cypher"))
        + glob.glob(str(ROOT / "br-acc/api/src/bracc/queries/trilhas_futuras/tf_*.cypher"))
        + glob.glob(str(ROOT / "br-acc/api/src/bracc/queries/public_pattern_*.cypher"))
    )
    if len(cypher_files) != 108:
        errors.append(f"Esperados 108 arquivos Cypher de trilhas, encontrados {len(cypher_files)}.")
    required_markers = [
        "Terminologia Jurídica:",
        "Fundamentação Legal Verificada:",
        "Referência",
        "https://",
    ]
    for p_str in cypher_files:
        p = Path(p_str)
        rel = p.relative_to(ROOT)
        lines = p.read_text(encoding="utf-8").splitlines()
        header_lines: list[str] = []
        for ln in lines:
            s = ln.strip()
            if s.startswith("//") or s == "":
                header_lines.append(ln)
            else:
                break
        header = "\n".join(header_lines)
        for marker in required_markers:
            if marker not in header:
                errors.append(f"{rel}: Cabeçalho Cypher ausente ou incompleto (falta '{marker}').")
    return errors


def check_live_tcu(registry: dict) -> list[str]:
    errors: list[str] = []

    def fetch_json(url: str) -> dict:
        for attempt in range(4):
            try:
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": "BR-ACC-LegalVerifier/1.0", "Accept": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(0.5 * (attempt + 1))
        return {}

    for label, item in registry["acordaos"].items():
        num, ano, col = item["numero"], item["ano"], item["colegiado"]
        url = (
            "https://pesquisa.apps.tcu.gov.br/rest/publico/base/acordao-completo/"
            f"documentosResumidos?termo={urllib.parse.quote(f'{num}/{ano}')}&quantidade=10&inicio=0"
        )
        data = fetch_json(url)
        matched = [
            d
            for d in data.get("documentos", [])
            if str(d.get("NUMACORDAO")) == num
            and str(d.get("ANOACORDAO")) == ano
            and str(d.get("COLEGIADO")) == col
        ]
        if not matched:
            errors.append(f"LIVE TCU: Acórdão {label} não confirmado em acordao-completo.")

    for label, item in registry["sumulas"].items():
        if item["orgao"] != "TCU":
            continue
        num = item["numero"]
        url = (
            "https://pesquisa.apps.tcu.gov.br/rest/publico/base/sumula/"
            f"documentosResumidos?termo={num}&filtro=NUMERO:{num}&quantidade=2&inicio=0"
        )
        data = fetch_json(url)
        if not data.get("documentos"):
            errors.append(f"LIVE TCU: Súmula TCU nº {num} ({label}) não confirmada.")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida citações jurídicas e fontes oficiais do BR-ACC.")
    parser.add_argument("--live-tcu", action="store_true", help="Confirma ao vivo todos os acórdãos/súmulas na API do TCU.")
    args = parser.parse_args()

    registry = load_registry()
    errors: list[str] = []
    errors.extend(check_citations(registry))
    errors.extend(check_frontend_catalog(registry))
    errors.extend(check_cypher_headers())
    if args.live_tcu:
        errors.extend(check_live_tcu(registry))

    if errors:
        print(f"FALHA NA AUDITORIA JURÍDICA: {len(errors)} problema(s) encontrado(s):")
        for err in errors[:60]:
            print("  -", err)
        if len(errors) > 60:
            print(f"  ... (+{len(errors) - 60} mais)")
        return 1

    print("AUDITORIA JURÍDICA APROVADA: 0 violações, 90 trilhas frontend com fontes oficiais, 108 Cypher padronizados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
