import pytest
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch, MagicMock
from httpx import ASGITransport, AsyncClient
from bracc.services.tcc_diagnostic_service import EntityDiagnosticResponse, AnomalyItem
from bracc.services.tcc_ai_audit_service import (
    ChatTurn,
    _mask_cpf_value,
    _render_subgraph_xml_block,
    build_audit_prompt,
    emitir_parecer_ia,
    extract_cited_nodes,
    extract_subgraph_bundle,
    generate_local_fallback_report,
    read_graphrag_audit_logs,
    responder_chat_ia,
    verify_report_grounding,
)

@pytest.fixture
def mock_diagnostic() -> EntityDiagnosticResponse:
    return EntityDiagnosticResponse(
        target_id="4:fornecedor:123",
        target_labels=["Fornecedor"],
        target_name="EMPRESA DE TESTE LTDA",
        total_anomalias=2,
        score_risco="CRITICO",
        anomalias=[
            AnomalyItem(
                id="anom_1",
                tipo="CRONOLOGIA_REVERSA",
                titulo="Assinatura Anterior ao Edital",
                gravidade="CRITICA",
                explicacao_fato="Contrato assinado 10 dias antes do edital.",
                fundamentacao_legal="Lei 14.133/2021, Art. 11",
                nos_envolvidos=["4:contrato:1"],
            ),
            AnomalyItem(
                id="anom_2",
                tipo="CONLUIO_SOCIETARIO",
                titulo="Sócios Comuns Disputando",
                gravidade="ALTA",
                explicacao_fato="Compartilha sócio com empresa concorrente.",
                fundamentacao_legal="Art. 337-F do Código Penal",
                nos_envolvidos=["4:fornecedor:123", "4:fornecedor:456"],
            ),
        ],
        anomalous_node_ids=["4:contrato:1", "4:fornecedor:456"],
    )

@pytest.fixture
def mock_records() -> list[dict[str, Any]]:
    return [
        {
            "node_labels": ["Contrato"],
            "node_props": {
                "numero": "001/2024",
                "valor_final": 500000.0,
                "orgao_nome": "Prefeitura de Teste",
                "data_assinatura": "2024-01-15",
                "objeto": "Construção de escola municipal",
            },
        },
        {
            "node_labels": ["Sancao"],
            "node_props": {
                "tipo_sancao": "Impedimento de Licitar (CEIS)",
                "orgao_sancionador": "CGU",
                "data_inicio": "2023-05-10",
            },
        },
    ]

def test_build_audit_prompt(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_records: list[dict[str, Any]],
) -> None:
    prompt = build_audit_prompt(mock_diagnostic, mock_records)
    assert "EMPRESA DE TESTE LTDA" in prompt
    assert "CRONOLOGIA_REVERSA" in prompt
    assert "Impedimento de Licitar (CEIS)" in prompt
    assert "Prefeitura de Teste" in prompt
    assert "Tribunal de Contas da União" in prompt

def test_generate_local_fallback_report(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_records: list[dict[str, Any]],
) -> None:
    report = generate_local_fallback_report(mock_diagnostic, mock_records)
    assert "### 1. Identificação e Perfil da Entidade" in report
    assert "### 2. Histórico de Idoneidade e Antecedentes" in report
    assert "### 3. Análise Fática das Evidências e Anomalias do Grafo" in report
    assert "### 4. Matriz de Risco e Tipificação Jurídica" in report
    assert "### 5. Matriz Legal e Recomendações Periciais de Controle" in report
    assert "recomendação de inspeção documental e avaliação de medida cautelar" in report.lower()
    assert "veredito" not in report.lower()
    assert "EMPRESA DE TESTE LTDA" in report
    assert "R$ 500.000,00" in report
    assert "CRITICO" in report

@pytest.mark.asyncio
async def test_emitir_parecer_ia_fallback_sem_chave(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_records: list[dict[str, Any]],
) -> None:
    with patch("bracc.services.tcc_ai_audit_service.settings") as mock_settings:
        mock_settings.gemini_api_key = None
        mock_settings.gemini_model = "gemini-1.5-flash"
        mock_settings.gemini_temperature = 0.2
        mock_settings.gemini_timeout_seconds = 30.0

        resp = await emitir_parecer_ia(mock_diagnostic, mock_records)
        assert resp.target_name == "EMPRESA DE TESTE LTDA"
        assert resp.score_risco == "CRITICO"
        assert resp.modelo_utilizado == "heuristica-local-bracc"
        assert "Identificação e Perfil" in resp.parecer_markdown

@pytest.mark.asyncio
async def test_emitir_parecer_ia_mock_gemini_success(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_records: list[dict[str, Any]],
) -> None:
    with patch("bracc.services.tcc_ai_audit_service.settings") as mock_settings:
        mock_settings.gemini_api_key = "fake_key_123"
        mock_settings.gemini_model = "gemini-1.5-flash"
        mock_settings.gemini_temperature = 0.2
        mock_settings.gemini_timeout_seconds = 30.0

        with patch("bracc.services.tcc_ai_audit_service._query_gemini_model_sync") as mock_query:
            mock_query.return_value = "### PARECER TÉCNICO PERICIAL DO AUDITOR\n\nEmpresa de alto risco..."
            resp = await emitir_parecer_ia(mock_diagnostic, mock_records)

            assert resp.target_name == "EMPRESA DE TESTE LTDA"
            assert resp.modelo_utilizado == "gemini-1.5-flash"
            assert "PARECER TÉCNICO PERICIAL" in resp.parecer_markdown


def test_build_audit_prompt_with_context(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_records: list[dict[str, Any]],
) -> None:
    ctx = {
        "id_contrato": "CTR-999/2024",
        "dataset": "PNCP",
        "ano": 2024,
        "valor_contrato": 1500000.0,
        "anomalias": [
            {"categoryName": "Sobrepreço em Obras", "count": 2, "highlightText": "Sobrepreço de 25%"},
        ],
    }
    prompt = build_audit_prompt(mock_diagnostic, mock_records, context=ctx)
    assert "CTR-999/2024" in prompt
    assert "PNCP" in prompt
    assert "90 TIPOLOGIAS" in prompt
    assert "Sobrepreço em Obras" in prompt


def test_generate_local_fallback_report_with_context(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_records: list[dict[str, Any]],
) -> None:
    ctx = {
        "id_contrato": "CTR-999/2024",
        "dataset": "PNCP",
        "ano": 2024,
        "valor_contrato": 1500000.0,
        "anomalias": [
            {"categoryName": "Sobrepreço em Obras", "count": 2, "highlightText": "Sobrepreço de 25%"},
        ],
    }
    report = generate_local_fallback_report(mock_diagnostic, mock_records, context=ctx)
    assert "CTR-999/2024" in report
    assert "PNCP" in report
    assert "90 tipologias normativas" in report
    assert "Sobrepreço em Obras" in report


@pytest.fixture
def mock_real_cypher_records() -> list[dict[str, Any]]:
    return [
        {
            "center_id": "4:forn:99",
            "center_labels": ["Fornecedor"],
            "center_props": {
                "cnpj": "12345678000195",
                "nome": "CONSTRUTORA EXEMPLO S.A.",
                "capital_social": 50000.0,
                "cnae_principal": "4120400",
                "data_abertura": "2023-01-10",
                "situacao_cadastral": "ATIVA",
                "uf": "CE",
            },
            "network_signals": {
                "n_socios": 1,
                "socios": [
                    {
                        "id": "4:pers:10",
                        "nome": "MARIA TESTE SILVA",
                        "cpf_mascarado": "123.456.789-01",
                        "doc_key": "MARIA TESTE SILVA_456789",
                    }
                ],
                "public_agent_partners": [
                    {"nome": "MARIA TESTE SILVA", "tipo": "Servidor_Federal", "detalhe": "MINISTERIO TESTE"}
                ],
                "shared_sanctioned_firms": [],
                "empresa_doacoes_count": 1,
                "partner_doacoes_count": 0,
                "emendas_count": 0,
                "emendas_valor": 0.0,
            },
            "bidding_signals": {
                "n_editais_propostas": 5,
                "n_comp_editais": 4,
                "n_single_winner_comp": 3,
                "n_other_cancelled_comp": 1,
                "n_ceiling_hug_comp": 2,
                "max_co_comp": 2,
            },
            "c_id": "4:ctr:77",
            "c_props": {
                "id": "PNCP-CTR-77/2024",
                "numero": "77/2024",
                "valor_final": 1250000.0,
                "data_assinatura": "2024-03-20",
                "orgao_nome": "Prefeitura Municipal de Sobral",
                "orgao_cnpj": "07598634000137",
                "objeto": "Pavimentação asfáltica de vias urbanas",
            },
            "f_id": "4:forn:99",
            "f_props": {"cnpj": "12345678000195", "nome": "CONSTRUTORA EXEMPLO S.A."},
            "e_id": "4:ed:55",
            "e_props": {
                "id": "ED-55/2024",
                "modalidade": "Pregão Eletrônico",
                "data_publicacao": "2024-03-01",
                "valor_estimado": 1000000.0,
            },
            "sancoes": [
                {
                    "id": "4:sanc:1",
                    "id_sancao": "SANC-CEIS-1",
                    "origem": "CEIS",
                    "tipo": "Impedimento de Licitar",
                    "orgao_sancionador": "CGU",
                    "data_inicio": "2024-01-01",
                    "data_fim": "2026-01-01",
                }
            ],
        }
    ]


def test_real_cypher_subgraph_extraction_and_lgpd_masking(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    bundle = extract_subgraph_bundle(mock_diagnostic, mock_real_cypher_records)
    assert len(bundle["contratos"]) == 1
    assert bundle["contratos"][0]["numero"] == "77/2024"
    assert len(bundle["sancoes"]) == 1
    assert bundle["sancoes"][0]["origem"] == "CEIS"
    assert len(bundle["socios"]) == 1
    # CPF bruto precisa ser mascarado para padrão LGPD
    assert bundle["socios"][0]["cpf_mascarado"] == "***.456.789-**"
    assert "123.456.789-01" not in str(bundle["contexto_subgrafo"])

    prompt = build_audit_prompt(mock_diagnostic, mock_real_cypher_records)
    assert "<SUBGRAFO_NEO4J>" in prompt
    assert "77/2024" in prompt
    assert "R$ 1.250.000,00" in prompt
    assert "MARIA TESTE SILVA" in prompt
    assert "123.456.789-01" not in prompt
    assert "***.456.789-**" in prompt

    cited = extract_cited_nodes("12345678000195", "CONSTRUTORA EXEMPLO S.A.", ["Fornecedor"], mock_diagnostic, mock_real_cypher_records)
    cited_types = {c["tipo"] for c in cited}
    assert {"ALVO", "CONTRATO", "EDITAL", "SANCAO", "PERSON"}.issubset(cited_types)


def test_deterministic_grounding_verifier_detects_hallucinations(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    bundle = extract_subgraph_bundle(mock_diagnostic, mock_real_cypher_records)

    clean_report = """### 1. Identificação e Perfil da Entidade
Empresa CNPJ 12.345.678/0001-95 [CTR-01].
### 2. Histórico de Idoneidade e Antecedentes (CEIS / CNEP / CEPIM)
Sanção CEIS ativa de 01/01/2024 a 01/01/2026 [SANC-01].
### 3. Análise Fática das Evidências e Anomalias do Grafo
Contrato 77/2024 assinado em 20/03/2024 no valor de R$ 1.250.000,00 [CTR-01].
### 4. Matriz de Risco e Tipificação Jurídica
Risco crítico baseado em indícios fáticos.
### 5. Matriz Legal e Recomendações Periciais de Controle
Recomenda-se diligência documental."""
    ok_res = verify_report_grounding(clean_report, bundle, require_five_sections=True)
    assert ok_res.taxa_ancoragem == 1.0
    assert ok_res.secoes_completas == 5
    assert ok_res.linguagem_neutra is True
    assert ok_res.alertas_divergencia == []

    bad_report = (
        "### 1. Identificação e Perfil da Entidade\n"
        "A empresa CNPJ 99.888.777/0001-66 recebeu R$ 9.999.999,00 em 31/12/2099 com fraude comprovada "
        "e suspensão cautelar de saldos."
    )
    bad_res = verify_report_grounding(bad_report, bundle, require_five_sections=True)
    assert bad_res.taxa_ancoragem < 1.0
    assert bad_res.linguagem_neutra is False
    assert "fraude comprovada" in bad_res.termos_acusatorios
    assert "suspensão cautelar de saldos" in bad_res.termos_acusatorios
    assert len(bad_res.alertas_divergencia) == 3


@pytest.mark.asyncio
async def test_emitir_parecer_offline_preference_and_audit_log(
    tmp_path: Path,
    mock_diagnostic: EntityDiagnosticResponse,
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    log_file = tmp_path / "graphrag_audit.jsonl"
    with patch("bracc.services.tcc_ai_audit_service.settings") as mock_settings:
        mock_settings.gemini_api_key = "AIzaShouldNotBeUsedWhenOffline"
        mock_settings.gemini_model = "gemini-3.5-flash-lite"
        mock_settings.gemini_temperature = 0.2
        mock_settings.gemini_timeout_seconds = 30.0
        mock_settings.gemini_max_output_tokens = 3072
        mock_settings.llm_gateway_url = ""
        mock_settings.graphrag_audit_log_path = str(log_file)

        resp = await emitir_parecer_ia(
            mock_diagnostic,
            mock_real_cypher_records,
            modelo_preferido="offline",
        )
        assert resp.modelo_utilizado == "heuristica-local-bracc"
        assert resp.verificacao_ancoragem.secoes_completas == 5
        assert len(resp.perguntas_sugeridas) >= 2
        assert resp.contexto_subgrafo["total_contratos_no_subgrafo"] == 1
        assert log_file.exists()
        raw_log = log_file.read_text(encoding="utf-8")
        assert "AIzaShouldNotBeUsedWhenOffline" not in raw_log
        logs = read_graphrag_audit_logs(limit=10)
        assert len(logs) == 1
        assert logs[0]["mode"] == "report"
        assert logs[0]["request_id"] == resp.request_id


@pytest.mark.asyncio
async def test_gateway_routing_and_chat_turns(
    tmp_path: Path,
    mock_diagnostic: EntityDiagnosticResponse,
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    log_file = tmp_path / "graphrag_chat.jsonl"
    with patch("bracc.services.tcc_ai_audit_service.settings") as mock_settings:
        mock_settings.gemini_api_key = None
        mock_settings.gemini_model = "gemini-3.5-flash-lite"
        mock_settings.gemini_temperature = 0.2
        mock_settings.gemini_timeout_seconds = 30.0
        mock_settings.gemini_max_output_tokens = 3072
        mock_settings.llm_gateway_url = "http://127.0.0.1:8100"
        mock_settings.graphrag_audit_log_path = str(log_file)

        with patch("bracc.services.tcc_ai_audit_service._query_gateway_sync") as mock_gw:
            mock_gw.return_value = {
                "text": "Segundo [SANC-01] e [CTR-01], o contrato 77/2024 (R$ 1.250.000,00) foi assinado em 20/03/2024 durante vigência da sanção.",
                "model_id": "gemini-3.5-flash-lite",
                "prompt_tokens": 420,
                "output_tokens": 55,
            }
            chat_resp = await responder_chat_ia(
                question="Houve contrato assinado durante a vigência de sanção?",
                history=[ChatTurn(role="user", content="Resumo anterior"), ChatTurn(role="assistant", content="Parecer inicial")],
                diagnostic=mock_diagnostic,
                records=mock_real_cypher_records,
                modelo_preferido="gemini-3.5-flash-lite",
            )
            assert chat_resp.via_gateway is True
            assert chat_resp.modelo_utilizado == "gemini-3.5-flash-lite"
            assert chat_resp.tokens_prompt == 420
            assert chat_resp.tokens_saida == 55
            assert chat_resp.verificacao_ancoragem.taxa_ancoragem == 1.0
            mock_gw.assert_called_once()
            assert "123.456.789-01" not in mock_gw.call_args[0][1]["prompt"]


@pytest.mark.asyncio
async def test_auditor_virtual_chat_and_logs_routes_do_not_collide_with_entity_id(
    tmp_path: Path,
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    from fastapi import FastAPI
    from bracc.dependencies import get_session
    from bracc.routers.tcc.diagnostico_e_casos import router as tcc_router

    test_app = FastAPI()
    test_app.include_router(tcc_router, prefix="/api/v1/tcc")

    async def _fake_session():
        yield MagicMock()

    test_app.dependency_overrides[get_session] = _fake_session
    log_file = tmp_path / "router_audit.jsonl"

    with patch("bracc.services.tcc_ai_audit_service.settings") as mock_settings:
        mock_settings.gemini_api_key = None
        mock_settings.gemini_model = "gemini-3.5-flash-lite"
        mock_settings.gemini_temperature = 0.2
        mock_settings.gemini_timeout_seconds = 30.0
        mock_settings.gemini_max_output_tokens = 3072
        mock_settings.llm_gateway_url = ""
        mock_settings.graphrag_audit_log_path = str(log_file)

        with (
            patch("bracc.routers.tcc.diagnostico_e_casos.execute_query", new_callable=AsyncMock) as mock_eq,
            patch("bracc.routers.tcc.diagnostico_e_casos.fetch_company_cgu_dossier", new_callable=AsyncMock) as mock_cgu,
        ):
            mock_eq.return_value = mock_real_cypher_records
            mock_cgu.return_value = None

            transport = ASGITransport(app=test_app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                chat_res = await client.post(
                    "/api/v1/tcc/auditor-virtual/chat",
                    json={
                        "entity_id": "12345678000195",
                        "question": "Quais são os maiores contratos?",
                        "modelo_preferido": "offline",
                    },
                )
                assert chat_res.status_code == 200
                chat_data = chat_res.json()
                assert "answer_markdown" in chat_data
                assert "77/2024" in chat_data["answer_markdown"]

                logs_res = await client.get("/api/v1/tcc/auditor-virtual/logs?limit=5")
                assert logs_res.status_code == 200
                logs_data = logs_res.json()
                assert logs_data["total"] == 1
                assert logs_data["items"][0]["mode"] == "chat"


def test_grounding_verifier_handles_portuguese_scales_and_thousands(
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    diag = EntityDiagnosticResponse(
        target_id="12345678000195",
        target_labels=["Fornecedor"],
        target_name="CONSTRUTORA EXEMPLO S.A.",
        total_anomalias=1,
        score_risco="CRITICO",
        anomalous_node_ids=["4:ctr:77"],
        anomalias=[
            AnomalyItem(
                id="anom_cap",
                tipo="CAPITAL_DESPROPORCIONAL",
                titulo="Capital Social Desproporcional",
                gravidade="CRITICA",
                explicacao_fato="Contratos somam R$ 18.146.334,38 frente ao capital social de R$ 100.000,00.",
                fundamentacao_legal="Lei 14.133/2021",
                nos_envolvidos=["4:ctr:77"],
            )
        ],
    )
    bundle = extract_subgraph_bundle(diag, mock_real_cypher_records)

    ok_scaled = verify_report_grounding(
        "Os ajustes somam mais de R$ 18 milhões frente a R$ 100.000 declarados.",
        bundle,
        require_five_sections=False,
    )
    assert ok_scaled.taxa_ancoragem == 1.0
    assert ok_scaled.alertas_divergencia == []

    bad_scaled = verify_report_grounding(
        "O volume estimado alcançou R$ 50 milhões sem lastro.",
        bundle,
        require_five_sections=False,
    )
    assert bad_scaled.taxa_ancoragem == 0.0
    assert any("R$ 50 milhões" in d for d in bad_scaled.alertas_divergencia)


def test_mask_cpf_value_normalizes_neo4j_compact_mask() -> None:
    assert _mask_cpf_value("***244935**") == "***.244.935-**"
    assert _mask_cpf_value("***479905**") == "***.479.905-**"
    assert _mask_cpf_value("123.456.789-01") == "***.456.789-**"


def test_render_subgraph_xml_block_compacts_over_20_anomalies(
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    anoms = [
        AnomalyItem(
            id=f"a_{i}",
            tipo="CONTRATACAO_COM_SANCIONADO" if i < 25 else "SOBREPRECO",
            titulo=f"Ocorrência {i}",
            gravidade="CRITICA" if i < 25 else "ALTA",
            explicacao_fato=f"Fato {i} com valor R$ {10000 + i},00.",
            fundamentacao_legal="Lei 14.133/2021",
            nos_envolvidos=[],
        )
        for i in range(30)
    ]
    diag = EntityDiagnosticResponse(
        target_id="12345678000195",
        target_labels=["Fornecedor"],
        target_name="CONSTRUTORA EXEMPLO S.A.",
        total_anomalias=30,
        score_risco="CRITICO",
        anomalias=anoms,
        anomalous_node_ids=[],
    )
    bundle = extract_subgraph_bundle(diag, mock_real_cypher_records)
    rendered = _render_subgraph_xml_block(diag, bundle)
    assert "mais 10 ocorrência(s) adicional(is) no subgrafo, agrupadas por tipologia" in rendered
    assert "CONTRATACAO_COM_SANCIONADO=6" in rendered
    assert "SOBREPRECO=4" in rendered
    assert 10029.0 in bundle["allowed_amounts"]


def test_graphrag_injects_ssot_legal_basis_and_blocks_hallucinated_acordaos(
    mock_diagnostic: EntityDiagnosticResponse,
    mock_real_cypher_records: list[dict[str, Any]],
) -> None:
    from bracc.services.tcc_ai_audit_service import build_audit_system_instruction, build_chat_system_instruction

    ctx = {
        "anomalias": [
            {"categoryId": "cronologia", "categoryName": "Cronologia Reversa", "count": 2, "highlightText": "Assinatura anterior"},
        ]
    }
    prompt = build_audit_prompt(mock_diagnostic, mock_real_cypher_records, context=ctx)
    assert "Acórdão TCU nº 1.488/2023-Plenário" in prompt
    assert "2.441/2018" not in prompt
    assert "ANCORAGEM JURÍDICA ESTRITA" in prompt
    assert "ANCORAGEM JURÍDICA ESTRITA" in build_audit_system_instruction()
    assert "jamais invente números de Acórdãos ou Súmulas" in build_chat_system_instruction()

    bundle = extract_subgraph_bundle(mock_diagnostic, mock_real_cypher_records, context=ctx)
    ok_legal = verify_report_grounding(
        "Consoante Acórdão TCU nº 1.488/2023-Plenário e Súmula TCU nº 177, o indício demanda verificação.",
        bundle,
        require_five_sections=False,
    )
    assert ok_legal.taxa_ancoragem == 1.0
    assert ok_legal.alertas_divergencia == []

    bad_legal = verify_report_grounding(
        "Conforme Acórdão TCU nº 1.488/2020-Plenário e Súmula TCU nº 128, há infração.",
        bundle,
        require_five_sections=False,
    )
    assert bad_legal.taxa_ancoragem == 0.0
    assert any("1488/2020" in a for a in bad_legal.alertas_divergencia)
    assert any("128" in a for a in bad_legal.alertas_divergencia)
