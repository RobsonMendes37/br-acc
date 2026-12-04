import pytest
from bracc.services.isencoes_service import (
    carregar_catalogo_isencoes,
    obter_todas_raizes_cnpj_isentas,
    obter_regex_consolidada_isencoes,
    gerar_clausula_cypher_expurgo,
)


def test_catalogo_isencoes_carregamento() -> None:
    cat = carregar_catalogo_isencoes()
    assert "categorias" in cat
    assert len(cat["categorias"]) >= 8


def test_raizes_cnpj_isentas() -> None:
    raizes = obter_todas_raizes_cnpj_isentas()
    assert len(raizes) >= 50
    # Caixa, SERPRO, FINATEC, LIGHT devem estar presentes
    assert "00360305" in raizes
    assert "33683111" in raizes
    assert "37116704" in raizes
    assert "60444437" in raizes


def test_regex_consolidada_isencoes() -> None:
    regex = obter_regex_consolidada_isencoes()
    assert "caixa economica" in regex
    assert "serpro" in regex
    assert "finatec" in regex


def test_gerar_clausula_cypher_expurgo() -> None:
    clausula = gerar_clausula_cypher_expurgo("f")
    assert "NOT substring(coalesce(f.cnpj, ''), 0, 8) IN [" in clausula
    assert "'00360305'" in clausula
    assert "NOT toLower(coalesce(f.nome, f.razao_social, '')) =~" in clausula
