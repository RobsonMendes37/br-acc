"""
Módulo de Gestão de Isenções Institucionais e Falsos Positivos Estruturais do BR-ACC Audit.

Centraliza as entidades estatais, bancos públicos federais, concessionárias de serviços públicos
e fundações de apoio que possuem amparo legal expresso na Lei nº 14.133/2021 (Arts. 74 e 75)
e na Lei nº 13.303/2016, evitando erros de classificação (falsos positivos) nas consultas de auditoria.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, cast

CONFIG_PATH = Path(__file__).resolve().parent.parent / "data" / "isencoes_institucionais.json"


@lru_cache(maxsize=1)
def carregar_catalogo_isencoes() -> dict[str, Any]:
    """Carrega o catálogo JSON canônico de isenções institucionais."""
    if not CONFIG_PATH.exists():
        return {"categorias": []}
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        return cast(dict[str, Any], data)


def obter_todas_raizes_cnpj_isentas() -> list[str]:
    """Retorna lista única e ordenada de raízes de 8 dígitos de CNPJ de entidades isentas."""
    catalogo = carregar_catalogo_isencoes()
    raizes: set[str] = set()
    for cat in catalogo.get("categorias", []):
        for cnpj in cat.get("cnpjs_raiz_8_digitos", []):
            raizes.add(str(cnpj).strip()[:8])
    return sorted(list(raizes))


def obter_regex_consolidada_isencoes() -> str:
    """Retorna expressão regular combinada para validação textual de nomes institucionais."""
    catalogo = carregar_catalogo_isencoes()
    padroes: list[str] = []
    for cat in catalogo.get("categorias", []):
        p = str(cat.get("padrao_regex", "")).strip()
        if p:
            padroes.append(p)
    return "|".join(padroes)


def gerar_clausula_cypher_expurgo(fornecedor_alias: str = "f") -> str:
    """
    Gera a cláusula WHERE Cypher padronizada para expurgo de entidades públicas isentas.
    """
    raizes = obter_todas_raizes_cnpj_isentas()
    raizes_repr = ", ".join(f"'{r}'" for r in raizes)
    regex = obter_regex_consolidada_isencoes()

    return (
        f"NOT substring(coalesce({fornecedor_alias}.cnpj, ''), 0, 8) IN [{raizes_repr}]\n"
        f"  AND NOT toLower(coalesce({fornecedor_alias}.nome, {fornecedor_alias}.razao_social, '')) =~ '.*({regex}).*'"
    )


@lru_cache(maxsize=1)
def obter_raizes_set() -> set[str]:
    """Retorna conjunto de raízes de 8 dígitos de CNPJ para busca O(1)."""
    return set(obter_todas_raizes_cnpj_isentas())


@lru_cache(maxsize=1)
def obter_regex_compilada() -> re.Pattern[str] | None:
    """Retorna objeto Regex compilado para verificação rápida em memória."""
    rx_str = obter_regex_consolidada_isencoes()
    if rx_str:
        return re.compile(rx_str, re.IGNORECASE)
    return None


def is_institutional_exempt(cnpj: str | None = None, nome: str | None = None) -> bool:
    """
    Verifica se um fornecedor é uma entidade pública, estatal, concessionária ou fundação isenta.
    Retorna True caso o CNPJ ou o nome coincida com o catálogo oficial de isenções.
    """
    if cnpj:
        digits = re.sub(r"\D", "", str(cnpj))
        if len(digits) >= 8 and digits[:8] in obter_raizes_set():
            return True
    if nome:
        rx = obter_regex_compilada()
        if rx and rx.search(nome):
            return True
    return False
