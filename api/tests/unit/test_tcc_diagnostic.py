"""
Testes Unitários da Camada de Inteligência e Diagnóstico do TCC (BR-ACC Audit).

Valida deterministicamente as 6 regras de integridade (Lei 14.133/2021, Lei 8.666/1993,
CF/88, CEIS/CNEP e jurisprudência TCU), cálculo de prazos, explicabilidade fática e enquadramento legal.
"""

from bracc.services.tcc_diagnostic_service import (
    AnomalyItem,
    build_batch_summary,
    check_cronologia_reversa,
    check_dependencia_municipal,
    check_edital_relampago,
    check_fraude_me_epp,
    check_fuga_modalidade,
    check_inidoneidade,
    check_situacao_cadastral_inapta,
    check_sobrepreco,
    check_vigencia_efemera_alto_valor,
    compute_weighted_risk_score,
    diagnose_neighborhood,
    format_brl,
    format_date_br,
    parse_date,
)


def test_date_and_currency_formatters() -> None:
    # Teste de parse e formatação de datas
    d = parse_date("2021-11-29T15:40:35")
    assert d is not None
    assert d.year == 2021 and d.month == 11 and d.day == 29
    assert format_date_br(d) == "29/11/2021"
    assert format_date_br(None) == "N/D"

    # Teste de formatação monetária padrão BRL
    assert format_brl(1250000.50) == "R$ 1.250.000,50"
    assert format_brl(6300.0) == "R$ 6.300,00"
    assert format_brl(None) == "R$ 0,00"


def test_cronologia_reversa_detected() -> None:
    # Contrato assinado em 02/08/2021, edital publicado em 29/11/2021 (-119 dias)
    c_props = {"id": "CONTRATO-001", "data_assinatura": "2021-08-02", "valor_final": 50000.0}
    e_props = {"id": "EDITAL-001", "data_publicacao": "2021-11-29T10:00:00"}

    anomaly = check_cronologia_reversa("c:1", c_props, "e:1", e_props, "f:1")
    assert anomaly is not None
    assert anomaly.tipo == "CRONOLOGIA_REVERSA"
    assert anomaly.gravidade == "CRITICA"
    assert "119 dia(s)" in anomaly.explicacao_fato
    assert "Lei 14.133/2021" in anomaly.fundamentacao_legal
    assert anomaly.detalhes["dias_antecedencia"] == 119
    assert set(anomaly.nos_envolvidos) == {"c:1", "e:1", "f:1"}


def test_cronologia_reversa_regular_contract() -> None:
    # Contrato assinado 15 dias após o edital (regular quanto à anterioridade)
    c_props = {"id": "CONTRATO-OK", "data_assinatura": "2021-12-14", "valor_final": 50000.0}
    e_props = {"id": "EDITAL-OK", "data_publicacao": "2021-11-29T10:00:00"}

    anomaly = check_cronologia_reversa("c:1", c_props, "e:1", e_props)
    assert anomaly is None


def test_edital_relampago_detected() -> None:
    # Contrato assinado em 30/11/2021, 1 dia após a publicação do edital em 29/11/2021
    c_props = {"id": "CONTRATO-RELAMPAGO", "data_assinatura": "2021-11-30", "valor_final": 20000.0}
    e_props = {"id": "EDITAL-RELAMPAGO", "data_publicacao": "2021-11-29T10:00:00"}

    anomaly = check_edital_relampago("c:2", c_props, "e:2", e_props, "f:2")
    assert anomaly is not None
    assert anomaly.tipo == "EDITAL_RELAMPAGO"
    assert anomaly.gravidade == "ALTA"
    assert "1 dia(s)" in anomaly.explicacao_fato
    assert anomaly.detalhes["dias_prazo"] == 1
    assert "Lei 14.133/2021 Art. 55" in anomaly.fundamentacao_legal


def test_edital_relampago_sufficient_time() -> None:
    # Prazo de 10 dias úteis entre edital e contrato
    c_props = {"id": "CONTRATO-OK", "data_assinatura": "2021-12-10", "valor_final": 20000.0}
    e_props = {"id": "EDITAL-OK", "data_publicacao": "2021-11-29T10:00:00"}

    anomaly = check_edital_relampago("c:2", c_props, "e:2", e_props)
    assert anomaly is None


def test_sobrepreco_detected() -> None:
    # Estimado R$ 612,00, executado R$ 900,00 (+47.06% > 25%)
    c_props = {"id": "CONTRATO-SOBREPRECO", "valor_final": 900.0}
    e_props = {"id": "EDITAL-SOBREPRECO", "valor_estimado": 612.0}

    anomaly = check_sobrepreco("c:3", c_props, "e:3", e_props)
    assert anomaly is not None
    assert anomaly.tipo == "SOBREPRECO"
    assert anomaly.gravidade == "CRITICA"
    assert "+47.1%" in anomaly.titulo or "+47.1%" in anomaly.explicacao_fato
    assert anomaly.detalhes["acrescimo_percentual"] == 47.06
    assert "25%" in anomaly.fundamentacao_legal


def test_sobrepreco_within_legal_limit() -> None:
    # Acréscimo de 10% (dentro do limite legal de 25%)
    c_props = {"id": "CONTRATO-OK", "valor_final": 1100.0}
    e_props = {"id": "EDITAL-OK", "valor_estimado": 1000.0}

    anomaly = check_sobrepreco("c:3", c_props, "e:3", e_props)
    assert anomaly is None


def test_fuga_modalidade_detected() -> None:
    # Dispensa de R$ 350.000,00 (teto legal é ~R$ 108k)
    c_props = {"id": "CONTRATO-DISPENSA-GRANDE", "valor_final": 350000.0}
    e_props = {"id": "EDITAL-DISPENSA", "modalidade": "Dispensa de Licitação", "valor_estimado": 350000.0}

    anomaly = check_fuga_modalidade("c:4", c_props, "e:4", e_props)
    assert anomaly is not None
    assert anomaly.tipo == "FUGA_MODALIDADE"
    assert anomaly.gravidade == "ALTA"
    assert "R$ 350.000,00" in anomaly.explicacao_fato
    assert "Decreto Federal 11.871/2023" in anomaly.fundamentacao_legal


def test_fuga_modalidade_regular_dispensa() -> None:
    # Dispensa regular de pequeno valor R$ 15.000,00
    c_props = {"id": "CONTRATO-PEQUENO", "valor_final": 15000.0}
    e_props = {"id": "EDITAL-PEQUENO", "modalidade": "Dispensa", "valor_estimado": 15000.0}

    anomaly = check_fuga_modalidade("c:4", c_props, "e:4", e_props)
    assert anomaly is None


def test_inidoneidade_detected() -> None:
    # Contrato assinado em 01/12/2021 durante vigência de sanção (17/05/2021 a 17/05/2026)
    c_props = {"id": "CONTRATO-CEIS", "data_assinatura": "2021-12-01"}
    f_props = {"nome": "FORNECEDOR SANCIONADO LTDA", "cnpj": "11310685000270"}
    sancoes = [
        {
            "id": "s:1",
            "id_sancao": "12106",
            "tipo": "Impedimento de contratar",
            "data_inicio": "2021-05-17",
            "data_fim": "2026-05-17",
        }
    ]

    anomalies = check_inidoneidade("c:5", c_props, "f:5", f_props, sancoes)
    assert len(anomalies) == 1
    anom = anomalies[0]
    assert anom.tipo == "INIDONEIDADE_CEIS"
    assert anom.gravidade == "CRITICA"
    assert "01/12/2021" in anom.explicacao_fato
    assert "17/05/2021 a 17/05/2026" in anom.explicacao_fato
    assert "Lei 12.846/2013" in anom.fundamentacao_legal
    assert "s:1" in anom.nos_envolvidos


def test_inidoneidade_expired_sanction() -> None:
    # Sanção que já expirou antes da assinatura
    c_props = {"id": "CONTRATO-LIVRE", "data_assinatura": "2021-12-01"}
    f_props = {"nome": "FORNECEDOR RECUPERADO", "cnpj": "00000000000100"}
    sancoes = [
        {
            "id": "s:2",
            "id_sancao": "999",
            "tipo": "Suspensão temporária",
            "data_inicio": "2018-01-01",
            "data_fim": "2020-01-01",
        }
    ]

    anomalies = check_inidoneidade("c:5", c_props, "f:5", f_props, sancoes)
    assert len(anomalies) == 0


def test_dependencia_municipal_detected() -> None:
    # Fornecedor com 3 contratos totalizando R$ 450.000,00
    f_props = {"nome": "FORNECEDOR MONOPOLISTA", "cnpj": "12345678000199"}
    contratos = [
        ("c:1", {"valor_final": 150000.0}),
        ("c:2", {"valor_final": 200000.0}),
        ("c:3", {"valor_final": 100000.0}),
    ]

    anomaly = check_dependencia_municipal("f:10", f_props, contratos)
    assert anomaly is not None
    assert anomaly.tipo == "DEPENDENCIA_MUNICIPAL"
    assert anomaly.gravidade == "MEDIA"
    assert "3 contratos" in anomaly.explicacao_fato
    assert "R$ 450.000,00" in anomaly.explicacao_fato
    assert "Acórdãos TCU" in anomaly.fundamentacao_legal


def test_diagnose_neighborhood_aggregation() -> None:
    # Monta vizinhança simulada com anomalia de Cronologia Reversa e Inidoneidade
    records = [
        {
            "center_id": "4:empresa:1",
            "center_labels": ["Fornecedor"],
            "center_props": {"nome": "EMPRESA ALVO LTDA", "cnpj": "11222333000144"},
            "c_id": "4:contrato:1",
            "c_props": {"id": "CT-2021/01", "data_assinatura": "2021-08-01", "valor_final": 80000.0},
            "f_id": "4:empresa:1",
            "f_props": {"nome": "EMPRESA ALVO LTDA", "cnpj": "11222333000144"},
            "e_id": "4:edital:1",
            "e_props": {"id": "ED-2021/01", "data_publicacao": "2021-11-01"},
            "sancoes": [
                {
                    "id": "4:sancao:1",
                    "id_sancao": "CEIS-77",
                    "tipo": "Inidoneidade declarada pelo TCU",
                    "data_inicio": "2021-01-01",
                    "data_fim": "2025-01-01",
                }
            ],
        }
    ]

    report = diagnose_neighborhood(records)
    assert report.target_id == "4:empresa:1"
    assert report.target_name == "EMPRESA ALVO LTDA"
    assert report.score_risco == "CRITICO"
    assert report.total_anomalias == 2  # Cronologia Reversa + Inidoneidade CEIS
    assert len(report.anomalias) == 2
    assert "4:contrato:1" in report.anomalous_node_ids
    assert "4:empresa:1" in report.anomalous_node_ids


def test_build_batch_summary() -> None:
    records = [
        {
            "target_id": "4:entidade:A",
            "center_id": "4:entidade:A",
            "center_labels": ["Contrato"],
            "center_props": {"id": "CT-A"},
            "c_id": "4:entidade:A",
            "c_props": {"id": "CT-A", "data_assinatura": "2021-08-01", "valor_final": 10000.0},
            "e_id": "4:edital:A",
            "e_props": {"id": "ED-A", "data_publicacao": "2021-11-01"},
            "sancoes": [],
        }
    ]

    batch = build_batch_summary(records)
    assert "4:entidade:A" in batch
    summary = batch["4:entidade:A"]
    assert summary.total_anomalias == 1
    assert summary.score_risco == "CRITICO"
    assert summary.score_ponderado == 7.0
    assert summary.score_risco_calibrado == "BAIXO"
    assert len(summary.tags) >= 1


def test_weighted_risk_score_calibration() -> None:
    # 1. Inexigibilidade isolada não satura o score calibrado
    inexig = AnomalyItem(
        id="F1",
        tipo="FUGA_MODALIDADE",
        titulo="Fuga",
        gravidade="ALTA",
        explicacao_fato="Inexigibilidade",
        fundamentacao_legal="Lei 14.133",
        nos_envolvidos=[],
        detalhes={"modalidade": "Inexigibilidade de Licitação"},
    )
    sc1, tier1, _ = compute_weighted_risk_score([inexig])
    assert sc1 == 0.0
    assert tier1 == "BAIXO"

    # 2. Materialidade jurídica real (Inidoneidade CEIS + Sobrepreço) escala para CRITICO
    ceis = AnomalyItem(
        id="C1",
        tipo="INIDONEIDADE_CEIS",
        titulo="CEIS",
        gravidade="CRITICA",
        explicacao_fato="Sancionada",
        fundamentacao_legal="Lei 14.133",
        nos_envolvidos=[],
    )
    sp = AnomalyItem(
        id="S1",
        tipo="SOBREPRECO",
        titulo="Sobrepreço",
        gravidade="CRITICA",
        explicacao_fato="Sobrepreço",
        fundamentacao_legal="Lei 14.133",
        nos_envolvidos=[],
        detalhes={"acrescimo_percentual": 80.0},
    )
    sc2, tier2, brk2 = compute_weighted_risk_score([ceis, sp])
    assert sc2 == 70.0
    assert tier2 == "CRITICO"
    assert brk2["sancoes"] == 40.0
    assert brk2["sobrepreco_aditivos"] == 30.0


def test_calibrated_four_noisy_rules_and_isolation_cap() -> None:
    # 1. Dependência Municipal: multi-órgão equilibrado (40%/35%/25%) NÃO dispara falso 100%
    f_props = {"nome": "DISTRIBUIDORA NACIONAL LTDA", "cnpj": "11222333000188"}
    contratos_multi = [
        ("c:1", {"orgao_cnpj": "111", "orgao_nome": "Órgão A", "valor_final": 400000.0}),
        ("c:2", {"orgao_cnpj": "222", "orgao_nome": "Órgão B", "valor_final": 350000.0}),
        ("c:3", {"orgao_cnpj": "333", "orgao_nome": "Órgão C", "valor_final": 250000.0}),
    ]
    assert check_dependencia_municipal("f:1", f_props, contratos_multi) is None

    # Já >= 75% concentrado num único órgão dispara com porcentagem real
    contratos_conc = [
        ("c:1", {"orgao_cnpj": "111", "orgao_nome": "Prefeitura X", "valor_final": 450000.0}),
        ("c:2", {"orgao_cnpj": "111", "orgao_nome": "Prefeitura X", "valor_final": 400000.0}),
        ("c:3", {"orgao_cnpj": "222", "orgao_nome": "Órgão B", "valor_final": 150000.0}),
    ]
    dep = check_dependencia_municipal("f:1", f_props, contratos_conc)
    assert dep is not None
    assert dep.detalhes["taxa_concentracao"] == "85.0%"
    assert dep.detalhes["orgaos_distintos"] == 2

    # 2. Edital Relâmpago ignora Dispensa, Inexigibilidade e Carona SRP
    c_rel = {"id": "C-1", "data_assinatura": "2024-03-02", "valor_final": 90000.0, "objeto": "Aquisição direta"}
    assert check_edital_relampago("c:1", c_rel, "e:1", {"modalidade": "Dispensa de Licitação", "data_publicacao": "2024-03-01"}) is None
    assert check_edital_relampago("c:2", {"id": "C-2", "data_assinatura": "2024-03-02", "objeto": "Adesão à Ata Carona"}, "e:2", {"modalidade": "Pregão Eletrônico", "data_publicacao": "2024-03-01"}) is None
    assert check_edital_relampago("c:3", c_rel, "e:3", {"modalidade": "Pregão Eletrônico", "data_publicacao": "2024-03-01"}) is not None

    # 3. Fuga de Modalidade ignora Inexigibilidade e entidades públicas isentas (Banco do Brasil/Caixa/Fundações)
    assert check_fuga_modalidade("c:4", {"id": "C-4", "valor_final": 500000.0}, "e:4", {"modalidade": "Inexigibilidade", "valor_estimado": 500000.0}) is None
    assert check_fuga_modalidade(
        "c:5",
        {"id": "C-5", "valor_final": 500000.0, "data_assinatura": "2024-05-01"},
        "e:5",
        {"modalidade": "Dispensa de Licitação", "valor_estimado": 500000.0},
        f_props={"cnpj": "00360305000104", "nome": "CAIXA ECONOMICA FEDERAL"},
    ) is None

    # 4. Grande distribuidor com apenas falhas procedimentais em 200 contratos fica em BAIXO (< 15.0)
    proc_anoms = [
        AnomalyItem(id=f"CR_{i}", tipo="CRONOLOGIA_REVERSA", titulo="Cron", gravidade="CRITICA", explicacao_fato="...", fundamentacao_legal="...", nos_envolvidos=[])
        for i in range(10)
    ] + [
        AnomalyItem(id=f"ER_{i}", tipo="EDITAL_RELAMPAGO", titulo="Rel", gravidade="ALTA", explicacao_fato="...", fundamentacao_legal="...", nos_envolvidos=[])
        for i in range(10)
    ]
    sc_big, tier_big, _ = compute_weighted_risk_score(
        proc_anoms,
        context_metrics={
            "total_contracts": 200,
            "total_contracts_with_dates": 200,
            "total_competitive_contracts_with_dates": 180,
            "total_value": 5_000_000.0,
            "max_org_value": 100_000.0,
            "active_years": 5,
        },
    )
    assert sc_big <= 12.0
    assert tier_big == "BAIXO"


def test_cgu_mined_detectors_calibration_exempt_and_future_trails() -> None:
    import asyncio
    from bracc.routers.tcc.diagnostico_e_casos import get_trilhas_futuras

    # 1. Vigência efêmera + alto valor
    vig_anom = check_vigencia_efemera_alto_valor(
        "c:10",
        {
            "id": "CT-EFEMERO",
            "valor_final": 450000.0,
            "data_vigencia_inicio": "2024-06-01",
            "data_vigencia_fim": "2024-06-20",
        },
        "f:10",
    )
    assert vig_anom is not None
    assert vig_anom.tipo == "VIGENCIA_EFEMERA_ALTO_VALOR"
    assert vig_anom.detalhes["dias_vigencia"] == 19

    # 2. Fraude ME/EPP > R$ 4,8 milhões/ano
    me_anom = check_fraude_me_epp(
        "f:11",
        {"cnpj": "12345678000199", "nome": "COMERCIAL EXEMPLO LTDA ME"},
        [
            ("c:11a", {"data_assinatura": "2024-02-10", "valor_final": 2_900_000.0}),
            ("c:11b", {"data_assinatura": "2024-07-15", "valor_final": 2_400_000.0}),
        ],
    )
    assert me_anom is not None
    assert me_anom.tipo == "FRAUDE_BENEFICIO_ME_EPP"
    assert me_anom.gravidade == "CRITICA"

    # 3. Fornecedor com situação cadastral INAPTA contratado recentemente (>= 2023)
    inapta_anom = check_situacao_cadastral_inapta(
        "f:12",
        {"cnpj": "22333444000155", "nome": "FACHADA SERVICOS LTDA", "situacao_cadastral": "INAPTA"},
        [("c:12", {"data_assinatura": "2024-03-12", "valor_final": 150000.0})],
    )
    assert inapta_anom is not None
    assert inapta_anom.tipo == "FORNECEDOR_INAPTO_BAIXADO"

    # 4. Setor CNAE expandido (Automotivo/Posto fornecendo equipamento médico/hospitalar) e GDS + neutralidade de emendas
    diag = diagnose_neighborhood(
        [
            {
                "center_id": "4:f:13",
                "center_labels": ["Fornecedor"],
                "center_props": {
                    "cnpj": "33444555000166",
                    "nome": "AUTO PECAS EXEMPLO LTDA",
                    "cnae_principal": "4530703",
                    "clustering_coefficient": 0.62,
                    "triangles_count": 15,
                },
                "network_signals": {"emendas_count": 3, "emendas_valor": 900000.0},
                "c_id": "4:c:13",
                "c_props": {
                    "id": "CT-AUTO",
                    "data_assinatura": "2024-04-01",
                    "valor_final": 300000.0,
                    "objeto": "Aquisição de medicamento hospitalar",
                },
                "f_id": "4:f:13",
                "f_props": {
                    "cnpj": "33444555000166",
                    "nome": "AUTO PECAS EXEMPLO LTDA",
                    "cnae_principal": "4530703",
                    "clustering_coefficient": 0.62,
                    "triangles_count": 15,
                },
                "e_id": None,
                "e_props": {},
                "sancoes": [],
            }
        ]
    )
    tipos = {a.tipo for a in diag.anomalias}
    assert "INCOMPATIBILIDADE_CNAE" in tipos
    assert "CLUSTER_COLUSAO_GDS" in tipos
    assert "EMENDA_PARLAMENTAR_ALVO" in tipos
    assert "emendas" not in diag.score_detalhes

    # 5. Entidade institucional pública isenta sem sanções recebe score 0.0
    sc_exempt, tier_exempt, brk_exempt = compute_weighted_risk_score(
        [vig_anom],
        context_metrics={"total_contracts": 5, "total_value": 5_000_000.0, "is_institutional_exempt": True},
    )
    assert sc_exempt == 0.0
    assert tier_exempt == "BAIXO"
    assert "isencao_institucional" in brk_exempt

    # 6. Snapshot ruidoso fora da whitelist não infla score com outras_trilhas
    noisy_snap = AnomalyItem(
        id="TRILHA_capital_irrisorio_X",
        tipo="capital_irrisorio",
        titulo="Capital Social Irrisório",
        gravidade="MEDIA",
        explicacao_fato="Snapshot legado",
        fundamentacao_legal="TCU",
        nos_envolvidos=[],
    )
    sc_snap, tier_snap, brk_snap = compute_weighted_risk_score(
        [noisy_snap],
        context_metrics={"total_contracts": 5, "total_value": 50_000.0},
    )
    assert sc_snap == 0.0
    assert tier_snap == "BAIXO"
    assert "outras_trilhas" not in brk_snap

    # 7. Endpoint de trilhas futuras lista as 8 trilhas TF-01..TF-08 e seus blueprints Cypher
    futuras = asyncio.run(get_trilhas_futuras(incluir_cypher=True))
    assert futuras["total"] == 8
    codigos = {t["codigo"] for t in futuras["trilhas"]}
    assert codigos == {f"TF-0{i}" for i in range(1, 9)}
    assert all(len(t.get("cypher_blueprint", "")) > 50 for t in futuras["trilhas"])


def test_calibrated_four_noisy_rules_and_isolation_cap() -> None:
    # 1. Dependência Municipal: multi-órgão equilibrado (40%/35%/25%) NÃO dispara falso 100%
    f_props = {"nome": "DISTRIBUIDORA NACIONAL LTDA", "cnpj": "11222333000188"}
    contratos_multi = [
        ("c:1", {"orgao_cnpj": "111", "orgao_nome": "Órgão A", "valor_final": 400000.0}),
        ("c:2", {"orgao_cnpj": "222", "orgao_nome": "Órgão B", "valor_final": 350000.0}),
        ("c:3", {"orgao_cnpj": "333", "orgao_nome": "Órgão C", "valor_final": 250000.0}),
    ]
    assert check_dependencia_municipal("f:1", f_props, contratos_multi) is None

    # Já >= 75% concentrado num único órgão dispara com porcentagem real
    contratos_conc = [
        ("c:1", {"orgao_cnpj": "111", "orgao_nome": "Prefeitura X", "valor_final": 450000.0}),
        ("c:2", {"orgao_cnpj": "111", "orgao_nome": "Prefeitura X", "valor_final": 400000.0}),
        ("c:3", {"orgao_cnpj": "222", "orgao_nome": "Órgão B", "valor_final": 150000.0}),
    ]
    dep = check_dependencia_municipal("f:1", f_props, contratos_conc)
    assert dep is not None
    assert dep.detalhes["taxa_concentracao"] == "85.0%"
    assert dep.detalhes["orgaos_distintos"] == 2

    # 2. Edital Relâmpago ignora Dispensa, Inexigibilidade e Carona SRP
    c_rel = {"id": "C-1", "data_assinatura": "2024-03-02", "valor_final": 90000.0, "objeto": "Aquisição direta"}
    assert check_edital_relampago("c:1", c_rel, "e:1", {"modalidade": "Dispensa de Licitação", "data_publicacao": "2024-03-01"}) is None
    assert check_edital_relampago("c:2", {"id": "C-2", "data_assinatura": "2024-03-02", "objeto": "Adesão à Ata Carona"}, "e:2", {"modalidade": "Pregão Eletrônico", "data_publicacao": "2024-03-01"}) is None
    assert check_edital_relampago("c:3", c_rel, "e:3", {"modalidade": "Pregão Eletrônico", "data_publicacao": "2024-03-01"}) is not None

    # 3. Fuga de Modalidade ignora Inexigibilidade e entidades públicas isentas (Banco do Brasil/Caixa/Fundações)
    assert check_fuga_modalidade("c:4", {"id": "C-4", "valor_final": 500000.0}, "e:4", {"modalidade": "Inexigibilidade", "valor_estimado": 500000.0}) is None
    assert check_fuga_modalidade(
        "c:5",
        {"id": "C-5", "valor_final": 500000.0, "data_assinatura": "2024-05-01"},
        "e:5",
        {"modalidade": "Dispensa de Licitação", "valor_estimado": 500000.0},
        f_props={"cnpj": "00360305000104", "nome": "CAIXA ECONOMICA FEDERAL"},
    ) is None

    # 4. Grande distribuidor com apenas falhas procedimentais em 200 contratos fica em BAIXO (< 15.0)
    proc_anoms = [
        AnomalyItem(id=f"CR_{i}", tipo="CRONOLOGIA_REVERSA", titulo="Cron", gravidade="CRITICA", explicacao_fato="...", fundamentacao_legal="...", nos_envolvidos=[])
        for i in range(10)
    ] + [
        AnomalyItem(id=f"ER_{i}", tipo="EDITAL_RELAMPAGO", titulo="Rel", gravidade="ALTA", explicacao_fato="...", fundamentacao_legal="...", nos_envolvidos=[])
        for i in range(10)
    ]
    sc_big, tier_big, _ = compute_weighted_risk_score(
        proc_anoms,
        context_metrics={
            "total_contracts": 200,
            "total_contracts_with_dates": 200,
            "total_competitive_contracts_with_dates": 180,
            "total_value": 5_000_000.0,
            "max_org_value": 100_000.0,
            "active_years": 5,
        },
    )
    assert sc_big <= 12.0
    assert tier_big == "BAIXO"


def test_extended_network_and_cadastral_trails() -> None:
    records = [
        {
            "center_id": "4:f:1",
            "center_labels": ["Fornecedor"],
            "center_props": {
                "cnpj": "12345678000195",
                "nome": "CONSTRUTORA NOVA LTDA",
                "capital_social": 1000.0,
                "data_abertura": "2024-01-10",
                "cnae_principal": "4120400",
            },
            "network_signals": {
                "n_socios": 1,
                "shared_sanctioned_firms": [{"cnpj": "99888777000166", "nome": "SANCIONADA SA", "origem": "Sancao_CEIS"}],
                "public_agent_partners": [{"nome": "FULANO SERVIDOR", "tipo": "Servidor_Federal", "detalhe": "MEC"}],
                "cobid_shared_partner_count": 2,
                "cobid_cnpjs": ["22333444000155"],
                "emendas_count": 2,
                "emendas_valor": 500000.0,
            },
            "c_id": "4:c:1",
            "c_props": {
                "id": "CT-01",
                "orgao_cnpj": "00111222000133",
                "orgao_nome": "Prefeitura Teste",
                "data_assinatura": "2024-03-01",
                "valor_inicial": 50000.0,
                "valor_final": 65000.0,
                "objeto": "Fornecimento de merenda escolar",
            },
            "f_id": "4:f:1",
            "f_props": {
                "cnpj": "12345678000195",
                "nome": "CONSTRUTORA NOVA LTDA",
                "capital_social": 1000.0,
                "data_abertura": "2024-01-10",
                "cnae_principal": "4120400",
            },
            "e_id": "4:e:1",
            "e_props": {"id": "ED-01", "modalidade": "Dispensa de Licitação", "data_publicacao": "2024-02-20", "valor_estimado": 65000.0},
            "sancoes": [{"id": "4:s:hist", "id_sancao": "S-1", "origem": "CEIS", "tipo": "Suspensão", "data_inicio": "2020-01-01", "data_fim": "2021-01-01"}],
        },
        {
            "center_id": "4:f:1",
            "center_labels": ["Fornecedor"],
            "center_props": {"cnpj": "12345678000195", "nome": "CONSTRUTORA NOVA LTDA"},
            "network_signals": {},
            "c_id": "4:c:2",
            "c_props": {
                "id": "CT-02",
                "orgao_cnpj": "00111222000133",
                "orgao_nome": "Prefeitura Teste",
                "data_assinatura": "2024-04-01",
                "valor_inicial": 500000.0,
                "valor_final": 700000.0,
                "objeto": "Fornecimento de merenda escolar",
            },
            "f_id": "4:f:1",
            "f_props": {
                "cnpj": "12345678000195",
                "nome": "CONSTRUTORA NOVA LTDA",
                "capital_social": 1000.0,
                "data_abertura": "2024-01-10",
                "cnae_principal": "4120400",
            },
            "e_id": "4:e:2",
            "e_props": {"id": "ED-02", "modalidade": "Dispensa de Licitação", "data_publicacao": "2024-03-20", "valor_estimado": 500000.0},
            "sancoes": [],
        },
    ]

    diag = diagnose_neighborhood(records)
    tipos = {a.tipo for a in diag.anomalias}
    assert "ADITIVO_EXCESSIVO" in tipos
    assert "FRACIONAMENTO_DESPESA" in tipos
    assert "SANCAO_HISTORICA_CGU" in tipos
    assert "CONLUIO_PROPOSTAS_SOCIOS_COMUNS" in tipos
    assert "SOCIO_EMPRESA_SANCIONADA" in tipos
    assert "SOCIO_SERVIDOR_PEP" in tipos
    assert "CAPITAL_SOCIAL_IRRISORIO" in tipos
    assert "EMPRESA_BEBE" in tipos
    assert "INCOMPATIBILIDADE_CNAE" in tipos
    assert "EMENDA_PARLAMENTAR_ALVO" in tipos
    assert diag.score_risco_calibrado == "CRITICO"


def test_cgu_lakehouse_client_and_diagnostic_blindspot_separation(monkeypatch) -> None:
    import asyncio
    from unittest.mock import AsyncMock, MagicMock, patch
    from bracc.routers.tcc.diagnostico_e_casos import get_entity_diagnostic
    from bracc.services.cgu_lakehouse_client import clear_cgu_cache, summarize_cgu_dossier

    clear_cgu_cache()
    raw_cgu = {
        "queried_cnpj": "08902352000144",
        "llm_judgments": [
            {
                "report_id": 1526242,
                "cnpj": "08902352000144",
                "entity_name": "JJ SERVICOS LABORATORIAIS LTDA",
                "prompt_version": "v2.2-top",
                "entity_role_llm": "ALVO_IRREGULARIDADE_CONFIRMADA",
                "cgu_status": "CONFIRMADA",
                "typologies": ["PAGAMENTO_SEM_LASTRO"],
                "damage_brl": 185000.0,
                "literal_quote": "pagamento sem lastro contratual comprovado",
                "quote_verified": True,
                "confidence": 0.95,
                "judge_rationale": "Mantido pelo Juiz Adversarial.",
                "bracc_aligned_trails": ["ADITIVO_EXCESSIVO", "FUGA_MODALIDADE"],
                "title": "Auditoria Municipal de Saúde",
                "audited_unit": "Prefeitura Municipal de Exemplo",
                "uf": "BA",
                "published_year": 2024,
            }
        ],
        "deterministic_v53": [],
    }
    summary = summarize_cgu_dossier(raw_cgu)
    assert summary is not None
    assert summary["confirmed_targets_count"] == 1
    assert summary["has_confirmed_cgu_finding"] is True

    # Simulate Neo4j returning empty (43.3% municipal blindspot) while CGU Lakehouse confirms irregularity
    async def _run():
        with patch("bracc.routers.tcc.diagnostico_e_casos.execute_query", new=AsyncMock(return_value=[])):
            with patch(
                "bracc.routers.tcc.diagnostico_e_casos.fetch_company_cgu_dossier",
                new=AsyncMock(return_value=summary),
            ):
                resp = await get_entity_diagnostic("08902352000144", session=MagicMock(), include_cgu=True)
                assert resp.target_id == "08902352000144"
                assert resp.target_name == "JJ SERVICOS LABORATORIAIS LTDA"
                assert "CGU_Lakehouse" in resp.target_labels
                assert resp.cgu_lakehouse is not None
                assert resp.cgu_lakehouse["confirmed_targets_count"] == 1
                # Structural score MUST stay leak-free (0.0), while operational score reflects CGU finding (45.0)
                assert resp.score_ponderado == 0.0
                assert resp.score_operacional_com_cgu == 45.0

    asyncio.run(_run())


def test_bidding_signals_trails_and_exemptions() -> None:
    from bracc.services.tcc_diagnostic_service import check_bidding_signals

    fp = {"cnpj": "12345678000195", "nome": "EMPRESA TESTE LICITANTE LTDA"}
    bidding_signals = {
        "n_editais_propostas": 10,
        "n_comp_editais": 6,
        "n_single_winner_comp": 3,
        "n_single_winner_comp_100k": 2,
        "n_other_cancelled_comp": 2,
        "n_ceiling_hug_comp": 1,
        "total_valor_propostas": 1_200_000.0,
        "top_co_partners": [{"cnpj": "99888777000166", "editais_juntos": 4}],
        "max_co_comp": 4,
        "single_winner_samples": [{"edital_id": "ED-1", "modalidade": "Pregão - Eletrônico", "valor": 250000.0}],
        "other_cancelled_samples": [{"edital_id": "ED-2", "modalidade": "Pregão - Eletrônico", "cancelados": 1}],
        "ceiling_hug_samples": [{"edital_id": "ED-3", "valor_proposta": 100000.0, "valor_estimado": 100500.0}],
    }
    anoms = check_bidding_signals("4:f:1", fp, bidding_signals)
    tipos = {a.tipo for a in anoms}
    assert tipos == {
        "LICITANTE_UNICO_COMPETITIVO",
        "CANCELAMENTO_CONCORRENTE_EDITAL",
        "CO_VENCEDOR_RECORRENTE_COMPETITIVO",
        "PROPOSTA_NO_TETO_COMPETITIVO",
    }
    assert all("14.133/2021" in a.fundamentacao_legal or "337-F" in a.fundamentacao_legal for a in anoms)

    # Pontuação Empirical Bayes no motor calibrado
    sc_bid, tier_bid, brk_bid = compute_weighted_risk_score(
        anoms,
        context_metrics={
            "total_contracts": 6,
            "total_contracts_with_dates": 6,
            "total_competitive_contracts_with_dates": 6,
            "total_value": 1_200_000.0,
            "max_org_value": 400_000.0,
            "max_org_share": 0.33,
            "active_years": 2,
            "bidding_signals": bidding_signals,
        },
    )
    assert brk_bid.get("competitividade_propostas", 0.0) >= 20.0
    assert sc_bid >= 25.0
    assert tier_bid in ("MEDIO", "ALTO", "CRITICO")

    # Entidade estatal isenta e entrada vazia/ausente não quebram nem disparam alertas
    exempt_fp = {"cnpj": "00360305000104", "nome": "CAIXA ECONOMICA FEDERAL"}
    assert check_bidding_signals("4:f:cef", exempt_fp, bidding_signals) == []
    assert check_bidding_signals("4:f:empty", fp, {}) == []


def test_hybrid_ml_service_prediction_and_explanations(tmp_path) -> None:
    import json
    from bracc.services.tcc_hybrid_ml_service import (
        FEATURE_SPECS,
        clear_hybrid_ml_cache,
        extract_structural_feature_vector,
        predict_hybrid_ml_risk,
    )

    clear_hybrid_ml_cache()
    ceis_only = [
        AnomalyItem(
            id="INID_1",
            tipo="INIDONEIDADE_CEIS",
            titulo="CEIS",
            gravidade="CRITICA",
            explicacao_fato="CEIS",
            fundamentacao_legal="Lei 14.133",
            nos_envolvidos=[],
        )
    ]
    feats = extract_structural_feature_vector(
        ceis_only,
        context_metrics={
            "total_contracts": 4,
            "total_contracts_with_dates": 4,
            "total_competitive_contracts_with_dates": 4,
            "total_value": 800_000.0,
            "max_org_share": 0.85,
            "active_years": 2,
        },
        network_signals={"n_socios": 2, "shared_sanctioned_firms": [{"cnpj": "111"}]},
        bidding_signals={
            "n_editais_propostas": 5,
            "n_comp_editais": 4,
            "n_single_winner_comp": 2,
            "n_single_winner_comp_100k": 1,
            "n_other_cancelled_comp": 1,
            "n_ceiling_hug_comp": 0,
            "total_valor_propostas": 500_000.0,
            "top_co_partners": [],
            "max_co_comp": 0,
        },
        f_props={"clustering_coefficient": 0.5, "triangles_count": 3},
    )
    # Garante estrito No-CEIS no vetor de features
    assert len(feats) == len(FEATURE_SPECS)
    assert all("ceis" not in k and "sanc" not in k for k in feats)
    assert feats["eb_sb_comp"] > 0.0
    assert feats["has_ep"] == 1.0

    # Modelo sintético exportado valida cálculo de sigmoid e top fatores em português
    feat_names = [k for k, _ in FEATURE_SPECS]
    weights = [0.0] * len(feat_names)
    weights[feat_names.index("eb_sb_comp")] = 3.0
    weights[feat_names.index("max_org_share")] = 0.9
    model_file = tmp_path / "hybrid_ml_test.json"
    model_file.write_text(
        json.dumps(
            {
                "features": feat_names,
                "means": [0.0] * len(feat_names),
                "scales": [1.0] * len(feat_names),
                "weights": weights,
                "intercept": -0.5,
            }
        ),
        encoding="utf-8",
    )
    score_ml, top_factors = predict_hybrid_ml_risk(feats, model_path=model_file, top_k=3)
    assert score_ml is not None
    assert 50.0 < score_ml <= 100.0
    assert len(top_factors) == 2
    assert top_factors[0]["feature"] == "eb_sb_comp"
    assert "Vencedor" in top_factors[0]["label"] or "vencedor" in top_factors[0]["label"]


def test_catalog_has_90_trails_with_bidding_queries_and_routes() -> None:
    from bracc.routers.tcc.trilhas_avancadas_pncp import router as pncp_router
    from bracc.services.neo4j_service import CypherLoader
    from bracc.services.snapshot_core_service import CATEGORY_QUERY_MAP
    from bracc.services.tcc_query_service import DEFAULT_SORTS, SORT_WHITELISTS

    assert len(CATEGORY_QUERY_MAP) == 90

    new_trails = {
        "licitante_unico_competitivo": "/licitante-unico-competitivo",
        "cancelamento_concorrente_edital": "/cancelamento-concorrente-edital",
        "co_vencedor_recorrente_competitivo": "/co-vencedor-recorrente-competitivo",
        "proposta_no_teto_competitivo": "/proposta-no-teto-competitivo",
    }
    route_paths = {getattr(r, "path", "") for r in pncp_router.routes}
    for trail_id, ep in new_trails.items():
        qname = CATEGORY_QUERY_MAP[trail_id]
        cypher = CypherLoader.load(qname)
        assert "ENVIOU_PROPOSTA" in cypher
        assert "Lei nº" in cypher or "Código Penal" in cypher
        assert qname in SORT_WHITELISTS
        assert qname in DEFAULT_SORTS
        assert ep in route_paths


def test_elkan_prior_calibration_and_ensemble_score() -> None:
    import hashlib
    from pathlib import Path
    from bracc.services.tcc_hybrid_ml_service import (
        clear_hybrid_ml_cache,
        compute_elkan_prior_calibrated_score,
        extract_structural_feature_vector,
        predict_hybrid_ml_bundle,
    )

    model_file = Path(__file__).resolve().parents[2] / "data" / "hybrid_ml_model_2022_2024.json"
    assert model_file.exists()
    assert (
        hashlib.sha256(model_file.read_bytes()).hexdigest()
        == "5fdc44375cb7ac73d0ce40fd465a7cac568621f5d3b8446741d422dffeb006ba"
    )

    # Monotonicidade e compensação da inflação de class_weight='balanced' (422 vs 1000)
    cal_50 = compute_elkan_prior_calibrated_score(50.0, 422, 1000)
    cal_75 = compute_elkan_prior_calibrated_score(75.0, 422, 1000)
    cal_90 = compute_elkan_prior_calibrated_score(90.0, 422, 1000)
    assert cal_50 < 50.0
    assert cal_50 < cal_75 < cal_90
    assert compute_elkan_prior_calibrated_score(62.5, 0, 0) == 62.5

    clear_hybrid_ml_cache()
    records = [
        {
            "center_id": "4:f:99",
            "center_labels": ["Fornecedor"],
            "center_props": {"cnpj": "12345678000195", "nome": "FORNECEDOR HIBRIDO LTDA"},
            "network_signals": {"n_socios": 1},
            "bidding_signals": {
                "n_editais_propostas": 5,
                "n_comp_editais": 4,
                "n_single_winner_comp": 2,
                "n_single_winner_comp_100k": 1,
                "n_other_cancelled_comp": 1,
                "n_ceiling_hug_comp": 0,
                "total_valor_propostas": 600_000.0,
                "top_co_partners": [],
                "max_co_comp": 0,
            },
            "c_id": "4:c:99",
            "c_props": {
                "id": "CT-99",
                "orgao_cnpj": "00111222000133",
                "orgao_nome": "Prefeitura Teste",
                "data_assinatura": "2024-06-15",
                "valor_inicial": 300_000.0,
                "valor_final": 450_000.0,
                "objeto": "Aquisição de equipamentos",
            },
            "f_id": "4:f:99",
            "f_props": {"cnpj": "12345678000195", "nome": "FORNECEDOR HIBRIDO LTDA"},
            "e_id": "4:e:99",
            "e_props": {"id": "ED-99", "modalidade": "Pregão Eletrônico", "data_publicacao": "2024-05-10", "valor_estimado": 300_000.0},
            "sancoes": [],
        }
    ]
    diag = diagnose_neighborhood(records)
    assert diag.score_hibrido_ml is not None
    assert diag.score_hibrido_ml_calibrado is not None
    assert diag.score_hibrido_ml_calibrado < diag.score_hibrido_ml
    assert diag.score_ensemble == min(100.0, round(0.5 * diag.score_ponderado + 0.5 * diag.score_hibrido_ml, 1))
    assert len(diag.ml_top_fatores) > 0

    feats = extract_structural_feature_vector(
        diag.anomalias,
        context_metrics={"total_contracts": 1, "total_contracts_with_dates": 1, "total_value": 450_000.0, "max_org_share": 1.0, "active_years": 1},
        network_signals={"n_socios": 1},
        bidding_signals=records[0]["bidding_signals"],
        f_props=records[0]["center_props"],
    )
    sc_b, sc_c, tops = predict_hybrid_ml_bundle(feats, model_path=model_file, top_k=3)
    assert sc_b == diag.score_hibrido_ml
    assert sc_c == diag.score_hibrido_ml_calibrado
    assert len(tops) == 3


def test_ai_audit_prompt_and_fallback_use_90_trails_and_ml_scores() -> None:
    from bracc.services.tcc_ai_audit_service import build_audit_prompt, generate_local_fallback_report
    from bracc.services.tcc_diagnostic_service import EntityDiagnosticResponse

    diag = EntityDiagnosticResponse(
        target_id="4:f:100",
        target_labels=["Fornecedor"],
        target_name="FORNECEDOR ALVO HIBRIDO LTDA",
        total_anomalias=1,
        score_risco="ALTO",
        score_ponderado=32.0,
        score_risco_calibrado="MEDIO",
        score_hibrido_ml=68.0,
        score_hibrido_ml_calibrado=47.3,
        score_ensemble=50.0,
        ml_top_fatores=[
            {"feature": "log_avg_val", "label": "Ticket médio contratual (log)", "valor": 13.5, "contribuicao_logit": 0.85}
        ],
        anomalias=[],
        anomalous_node_ids=[],
    )
    prompt = build_audit_prompt(diag, [])
    fallback = generate_local_fallback_report(diag, [])

    for txt in (prompt, fallback):
        assert "86 trilhas" not in txt
        assert "86 TRILHAS" not in txt
        assert "86 Trilhas" not in txt
        assert "90" in txt
        assert "50.0/100" in txt
        assert "47.3%" in txt
        assert "Ticket médio contratual (log)" in txt

