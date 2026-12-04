"""Modelos Pydantic de resposta para matrizes consolidadas de fornecedores e contratos."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class _CamelAliasModel(BaseModel):
    """Base Pydantic que aceita e serializa aliases camelCase preservando PEP 8 em Python."""

    model_config = ConfigDict(populate_by_name=True, serialize_by_alias=True)


class AnomalySummaryItem(_CamelAliasModel):
    category_id: str = Field(alias="categoryId")
    category_name: str = Field(alias="categoryName")
    accent_color: str = Field(default="#0284c7", alias="accentColor")
    count: int = 0
    highlight_text: str = Field(default="", alias="highlightText")
    items: list[dict[str, Any]] = Field(default_factory=list)


class VendorRiskSummaryModel(_CamelAliasModel):
    total_vendors: int = Field(alias="totalVendors")
    critical_count: int = Field(alias="criticalCount")
    total_value_under_risk: float = Field(alias="totalValueUnderRisk")
    avg_anomalies_per_vendor: str = Field(default="0.0", alias="avgAnomaliesPerVendor")


class VendorsFacetsModel(_CamelAliasModel):
    available_datasets: list[str] = Field(alias="availableDatasets")
    available_years: list[int] = Field(alias="availableYears")
    detected_categories: list[tuple[str, str]] = Field(alias="detectedCategories")
    top_entity_ref: str = Field(default="", alias="topEntityRef")


class VendorRiskItem(_CamelAliasModel):
    cnpj: str
    nome: str
    node_id: str | None = Field(default=None, alias="nodeId")
    score_risco: int = Field(alias="scoreRisco")
    nivel_risco: str = Field(alias="nivelRisco")
    total_contratos_unicos: int = Field(alias="totalContratosUnicos")
    total_ocorrencias: int = Field(alias="totalOcorrencias")
    valor_total_sob_risco: float = Field(alias="valorTotalSobRisco")
    contratos_ids: list[str] = Field(default_factory=list, alias="contratosIds")
    dataset: str
    datasets: list[str] = Field(default_factory=list)
    data_ultimo_contrato: str | None = Field(default=None, alias="dataUltimoContrato")
    ano: int | None = None
    anomalias: list[AnomalySummaryItem] = Field(default_factory=list)
    flag_outlier_extremo: bool = Field(default=False, alias="flagOutlierExtremo")


class VendorsDashboardResponse(_CamelAliasModel):
    summary: VendorRiskSummaryModel
    global_summary: VendorRiskSummaryModel = Field(alias="globalSummary")
    total: int
    total_unfiltered: int = Field(alias="totalUnfiltered")
    facets: VendorsFacetsModel
    top_entity_ref: str = Field(default="", alias="topEntityRef")


class VendorsPaginatedResponse(_CamelAliasModel):
    items: list[VendorRiskItem]
    total: int
    total_unfiltered: int = Field(alias="totalUnfiltered")
    page: int
    page_size: int
    total_pages: int
    summary: VendorRiskSummaryModel
    global_summary: VendorRiskSummaryModel = Field(alias="globalSummary")
    facets: VendorsFacetsModel | None = None


class ContractRiskSummaryModel(_CamelAliasModel):
    total_contracts: int = Field(alias="totalContracts")
    critical_count: int = Field(alias="criticalCount")
    total_value_under_risk: float = Field(alias="totalValueUnderRisk")
    avg_anomalies_per_contract: str = Field(default="0.0", alias="avgAnomaliesPerContract")


class ContractsFacetsModel(_CamelAliasModel):
    available_datasets: list[str] = Field(alias="availableDatasets")
    available_years: list[int] = Field(alias="availableYears")
    detected_categories: list[tuple[str, str]] = Field(alias="detectedCategories")
    show_older_option: bool = Field(default=False, alias="showOlderOption")


class ContractRiskItem(_CamelAliasModel):
    id_contrato: str = Field(alias="idContrato")
    orgao_nome: str = Field(alias="orgaoNome")
    orgao_cnpj: str = Field(alias="orgaoCnpj")
    fornecedor_nome: str = Field(alias="fornecedorNome")
    fornecedor_cnpj: str = Field(alias="fornecedorCnpj")
    valor_contrato: float = Field(alias="valorContrato")
    data_assinatura: str | None = Field(default=None, alias="dataAssinatura")
    ano: int | None = None
    dataset: str
    objeto: str | None = None
    score_risco: int = Field(alias="scoreRisco")
    nivel_risco: str = Field(alias="nivelRisco")
    total_tipologias: int = Field(alias="totalTipologias")
    anomalias: list[AnomalySummaryItem] = Field(default_factory=list)
    node_id: str | None = Field(default=None, alias="nodeId")
    flag_outlier_extremo: bool = Field(default=False, alias="flagOutlierExtremo")
    motivo_outlier: str | None = Field(default=None, alias="motivoOutlier")


class ContractsDashboardResponse(_CamelAliasModel):
    summary: ContractRiskSummaryModel
    global_summary: ContractRiskSummaryModel = Field(alias="globalSummary")
    total: int
    total_unfiltered: int = Field(alias="totalUnfiltered")
    facets: ContractsFacetsModel


class ContractsPaginatedResponse(_CamelAliasModel):
    items: list[ContractRiskItem]
    total: int
    total_unfiltered: int = Field(alias="totalUnfiltered")
    page: int
    page_size: int
    total_pages: int
    summary: ContractRiskSummaryModel
    global_summary: ContractRiskSummaryModel = Field(alias="globalSummary")
    facets: ContractsFacetsModel | None = None
