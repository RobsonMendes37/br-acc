#!/usr/bin/env python3
"""
BR-ACC Sovereign Intelligence — Gerador Completo 360° do Protótipo Visual (.pen)
Padrão Big Tech Diurno (Polaridade Positiva: Google Cloud Console / Linear Light / Palantir Light).
Cobertura Exaustiva: 35 Telas em 5 Seções (29 Desktop 1440x900 + 6 Mobile 390x844).
Zero Fundo Preto • Superfícies #FFFFFF sobre Canvas #F8FAFC • WCAG 2.2 AAA • Zero Roxo • Zero Jargão SHA-256.
"""

import json
import random
import string

random.seed(42)

def uid():
    return "".join(random.choices(string.ascii_letters + string.digits, k=6))

def t(content, name="Text", font="Plus Jakarta Sans", size=13, weight="400", fill="$ink-primary", line_height=1.4, extra=None):
    node = {
        "type": "text",
        "id": uid(),
        "name": name,
        "content": content,
        "fontFamily": font,
        "fontSize": size,
        "fontWeight": str(weight),
        "fill": fill,
        "lineHeight": line_height,
    }
    if extra:
        node.update(extra)
    return node

def tw(content, name="Text", font="Plus Jakarta Sans", size=12, weight="400", fill="$ink-secondary", line_height=1.45, extra=None):
    base = {"textGrowth": "fixed-width", "width": "fill_container"}
    if extra:
        base.update(extra)
    return t(content, name=name, font=font, size=size, weight=weight, fill=fill, line_height=line_height, extra=base)

def ic(icon_name, name="Icon", size=16, fill="$ink-secondary"):
    return {
        "type": "icon",
        "id": uid(),
        "name": name,
        "width": size,
        "height": size,
        "icon": icon_name,
        "library": "lucide",
        "fill": fill,
    }

def badge(label, tone="default", name=None):
    tones = {
        "crit": {"fill": "$crit-tint", "ink": "$crit-ink"},
        "warn": {"fill": "$warn-tint", "ink": "$warn-ink"},
        "med": {"fill": "$med-tint", "ink": "$med-ink"},
        "success": {"fill": "$success-tint", "ink": "$success-ink"},
        "brand": {"fill": "$brand-tint", "ink": "$brand-ink"},
        "dark": {"fill": "$ink-primary", "ink": "#FFFFFF"},
        "primary": {"fill": "$brand-blue", "ink": "#FFFFFF"},
        "default": {"fill": "$bg-subtle", "ink": "$ink-secondary"},
    }
    cfg = tones.get(tone, tones["default"])
    return {
        "type": "frame",
        "id": uid(),
        "name": name or f"Tag {label}",
        "height": 24,
        "fill": cfg["fill"],
        "cornerRadius": 999,
        "padding": [0, 10],
        "justifyContent": "center",
        "alignItems": "center",
        "children": [t(label, name="Label", size=11, weight="600", fill=cfg["ink"], line_height=1.1)],
    }

def dot_status(label, dot_color="#10B981", text_color="$ink-primary"):
    return {
        "type": "frame",
        "id": uid(),
        "name": f"Dot {label}",
        "gap": 7,
        "alignItems": "center",
        "children": [
            {"type": "ellipse", "id": uid(), "name": "Circle", "width": 8, "height": 8, "fill": dot_color},
            t(label, name="Label", size=12, weight="500", fill=text_color),
        ],
    }

def btn(label, variant="primary", icon_name=None, h=38, w="fit_content", f_size=12):
    styles = {
        "primary": {"bg": "$brand-blue", "fg": "#FFFFFF", "stroke": None},
        "dark": {"bg": "$ink-primary", "fg": "#FFFFFF", "stroke": None},
        "secondary": {"bg": "$bg-subtle", "fg": "$ink-primary", "stroke": None},
        "outline": {"bg": "$bg-surface", "fg": "$ink-primary", "stroke": "$border-base"},
        "danger": {"bg": "$crit-tint", "fg": "$crit-ink", "stroke": None},
    }[variant]
    node = {
        "type": "frame",
        "id": uid(),
        "name": f"Btn {label}",
        "width": w,
        "height": h,
        "gap": 7,
        "padding": [0, 14],
        "fill": styles["bg"],
        "cornerRadius": 8,
        "alignItems": "center",
        "justifyContent": "center",
        "children": [],
    }
    if styles["stroke"]:
        node["stroke"] = styles["stroke"]
        node["strokeWidth"] = 1
        node["strokeAlignment"] = "inner"
    if icon_name:
        node["children"].append(ic(icon_name, name="Ico", size=15, fill=styles["fg"]))
    node["children"].append(t(label, name="Lbl", size=f_size, weight="600", fill=styles["fg"], line_height=1.1))
    return node

def card(children, name="Card", w="fill_container", h=None, p=16, gap=10, layout="vertical", fill="$bg-surface", stroke="$border-base", radius=12, extra=None):
    node = {
        "type": "frame",
        "id": uid(),
        "name": name,
        "width": w,
        "fill": fill,
        "cornerRadius": radius,
        "stroke": stroke,
        "strokeWidth": 1,
        "strokeAlignment": "inner",
        "padding": p,
        "layout": layout,
        "gap": gap,
        "children": children,
    }
    if h is not None:
        node["height"] = h
    if extra:
        node.update(extra)
    return node

def cell(w, children, name="Cell", layout="vertical", gap=1):
    return {
        "type": "frame",
        "id": uid(),
        "name": name,
        "width": w,
        "clip": True,
        "layout": layout,
        "gap": gap,
        "children": children,
    }

def field(label, value, mono=False):
    return {
        "type": "frame", "id": uid(), "name": f"Field {label}", "width": "fill_container", "layout": "vertical", "gap": 5,
        "children": [
            t(label, size=12, weight="600", fill="$ink-secondary"),
            card([t(value, font="JetBrains Mono" if mono else "Plus Jakarta Sans", size=13, fill="$ink-primary")], name="Input", p=[0, 12], h=40, fill="$bg-surface", extra={"justifyContent": "center"}),
        ],
    }

def section_banner(x, y, step, title, subtitle, w):
    return {
        "type": "frame",
        "id": uid(),
        "x": x,
        "y": y,
        "name": f"Section {step} - {title}",
        "width": w,
        "height": 72,
        "fill": "$bg-surface",
        "cornerRadius": 12,
        "stroke": "$border-base",
        "strokeWidth": 1,
        "strokeAlignment": "inner",
        "padding": [0, 24],
        "justifyContent": "space_between",
        "alignItems": "center",
        "children": [
            {
                "type": "frame",
                "id": uid(),
                "name": "Left",
                "gap": 16,
                "alignItems": "center",
                "children": [
                    {
                        "type": "frame",
                        "id": uid(),
                        "name": "Pill",
                        "height": 28,
                        "padding": [0, 12],
                        "fill": "$ink-primary",
                        "cornerRadius": 6,
                        "alignItems": "center",
                        "justifyContent": "center",
                        "children": [t(step, name="Step", size=12, weight="700", fill="#FFFFFF")],
                    },
                    {
                        "type": "frame",
                        "id": uid(),
                        "name": "Titles",
                        "layout": "vertical",
                        "gap": 2,
                        "children": [
                            t(title, name="Title", size=18, weight="700", fill="$ink-primary", line_height=1.2),
                            t(subtitle, name="Subtitle", size=13, weight="400", fill="$ink-muted", line_height=1.2),
                        ],
                    },
                ],
            },
            badge("Big Tech Daylight Clean • #F8FAFC / #FFFFFF • WCAG 2.2 AAA", tone="brand"),
        ],
    }

def sidebar(active_item="riscos"):
    groups = [
        ("PAINEL & BUSCA", [
            {"id": "inicio", "label": "Painel inicial", "icon": "layout-dashboard", "badge": None},
            {"id": "busca", "label": "Busca de entidades", "icon": "search", "badge": None},
        ]),
        ("AUDITORIA & TRIAGEM", [
            {"id": "riscos", "label": "Central de riscos", "icon": "shield-alert", "badge": "86"},
            {"id": "matriz", "label": "Matriz analítica", "icon": "table", "badge": "1.2k"},
            {"id": "fornecedores", "label": "Sancionados CEIS", "icon": "user-x", "badge": "89"},
        ]),
        ("INTELIGÊNCIA 360º", [
            {"id": "empresa", "label": "Dossiê 360º empresa", "icon": "building-2", "badge": None},
            {"id": "grafo", "label": "Grafo de conluio 2D", "icon": "network", "badge": "IA"},
            {"id": "padroes", "label": "Padrões e baseline", "icon": "radar", "badge": None},
        ]),
        ("CONTROLE EXTERNO", [
            {"id": "investigacoes", "label": "Investigações", "icon": "folder-lock", "badge": "4"},
            {"id": "alertas", "label": "Alertas monitorados", "icon": "bell", "badge": "3"},
            {"id": "sincronizacao", "label": "Fontes de dados", "icon": "database", "badge": None},
        ]),
    ]
    nav_groups = []
    for g_title, items in groups:
        g_children = [
            {"type": "frame", "id": uid(), "name": "GTitle", "padding": [0, 10], "children": [t(g_title, name="GT", size=10, weight="700", fill="$ink-muted")]}
        ]
        for it in items:
            is_active = it["id"] == active_item
            row = {
                "type": "frame", "id": uid(), "name": f"Nav {it['label']}", "width": "fill_container", "height": 33, "cornerRadius": 8,
                "padding": [0, 10], "justifyContent": "space_between", "alignItems": "center",
                "children": [
                    {"type": "frame", "id": uid(), "name": "L", "gap": 9, "alignItems": "center", "children": [
                        ic(it["icon"], name="I", size=15, fill="$brand-blue" if is_active else "$ink-secondary"),
                        t(it["label"], name="T", size=12, weight="600" if is_active else "500", fill="$ink-primary" if is_active else "$ink-secondary"),
                    ]}
                ],
            }
            if is_active:
                row["fill"] = "$brand-tint"
            if it["badge"]:
                row["children"].append(badge(it["badge"], tone="brand" if is_active else "default"))
            g_children.append(row)
        nav_groups.append({"type": "frame", "id": uid(), "name": f"Group {g_title}", "width": "fill_container", "layout": "vertical", "gap": 2, "children": g_children})

    return {
        "type": "frame", "id": uid(), "name": "Sidebar", "width": 240, "height": "fill_container", "fill": "$bg-surface",
        "stroke": "$border-base", "strokeWidth": {"right": 1}, "strokeAlignment": "inner", "layout": "vertical", "justifyContent": "space_between",
        "children": [
            {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "layout": "vertical", "gap": 10, "children": [
                {"type": "frame", "id": uid(), "name": "Brand Bar", "width": "fill_container", "height": 58, "stroke": "$border-light", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner",
                 "padding": [0, 20], "justifyContent": "space_between", "alignItems": "center", "children": [
                     {"type": "frame", "id": uid(), "name": "Logo", "gap": 10, "alignItems": "center", "children": [
                         {"type": "frame", "id": uid(), "name": "Mark", "width": 28, "height": 28, "fill": "$brand-blue", "cornerRadius": 7, "justifyContent": "center", "alignItems": "center", "children": [t("BR", name="B", size=11, weight="700", fill="#FFFFFF")]},
                         t("BR-ACC Audit", name="Wordmark", size=15, weight="700", fill="$ink-primary"),
                     ]},
                     ic("panel-left", name="Collapse", size=16, fill="$ink-muted"),
                 ]},
                {"type": "frame", "id": uid(), "name": "Nav Wrap", "width": "fill_container", "layout": "vertical", "padding": [0, 12], "gap": 8, "children": nav_groups},
            ]},
            {"type": "frame", "id": uid(), "name": "User Footer", "width": "fill_container", "stroke": "$border-light", "strokeWidth": {"top": 1}, "strokeAlignment": "inner",
             "padding": [12, 16], "layout": "vertical", "gap": 8, "children": [
                 dot_status("Bases oficiais atualizadas", "#10B981", "$ink-secondary"),
                 {"type": "frame", "id": uid(), "name": "User Row", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                     {"type": "frame", "id": uid(), "name": "L", "gap": 10, "alignItems": "center", "children": [
                         {"type": "frame", "id": uid(), "name": "Av", "width": 32, "height": 32, "fill": "$brand-tint", "cornerRadius": 999, "justifyContent": "center", "alignItems": "center", "children": [t("DM", name="In", size=11, weight="700", fill="$brand-ink")]},
                         {"type": "frame", "id": uid(), "name": "Meta", "layout": "vertical", "children": [
                             t("Dr. Marcelo", name="N", size=12, weight="600", fill="$ink-primary"),
                             t("Auditor Federal TCU", name="R", size=10, weight="400", fill="$ink-muted"),
                         ]},
                     ]},
                     ic("settings", name="Set", size=16, fill="$ink-muted"),
                 ]},
             ]},
        ],
    }

def top_header(b1="Auditoria forense", b2="Central de riscos"):
    return {
        "type": "frame", "id": uid(), "name": "Top Header", "width": 1200, "height": 60, "fill": "$bg-surface",
        "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 24], "justifyContent": "space_between", "alignItems": "center",
        "children": [
            {"type": "frame", "id": uid(), "name": "Breadcrumbs", "gap": 8, "alignItems": "center", "children": [
                t(b1, name="B1", size=13, weight="500", fill="$ink-muted"),
                t("/", name="Sep", size=13, weight="400", fill="$ink-muted"),
                t(b2, name="B2", size=13, weight="600", fill="$ink-primary"),
            ]},
            {"type": "frame", "id": uid(), "name": "Controls", "gap": 12, "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "Global Search", "width": 290, "height": 38, "fill": "$bg-subtle", "cornerRadius": 8,
                 "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner", "padding": [0, 12], "justifyContent": "space_between", "alignItems": "center", "children": [
                     {"type": "frame", "id": uid(), "name": "L", "gap": 8, "alignItems": "center", "children": [
                         ic("search", name="S", size=15, fill="$ink-muted"),
                         t("Buscar CNPJ, sócio ou contrato...", name="Ph", size=12, fill="$ink-muted"),
                     ]},
                     badge("⌘K", tone="default"),
                 ]},
                dot_status("Base atualizada • Hoje 06:00", "#10B981", "$ink-secondary"),
                btn("Sincronizar base", variant="outline", icon_name="refresh-cw", h=38),
            ]},
        ],
    }

def kpi_card(title, value, hint, badge_text=None, badge_tone="default"):
    top_children = [t(title, name="Lbl", size=12, weight="500", fill="$ink-secondary")]
    if badge_text:
        top_children.append(badge(badge_text, tone=badge_tone))
    return card(
        name=f"KPI {title}", p=16, gap=8,
        children=[
            {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": top_children},
            t(value, name="Val", font="JetBrains Mono", size=22, weight="700", fill="$ink-primary"),
            t(hint, name="Hint", size=11, weight="500", fill="$ink-muted"),
        ],
    )

def desktop_shell(name, x, y, active_nav, b1, b2, body_node):
    return {
        "type": "frame", "id": uid(), "name": name, "x": x, "y": y, "width": 1440, "height": 900, "clip": True,
        "fill": "$bg-canvas", "cornerRadius": 14, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "children": [
            sidebar(active_nav),
            {"type": "frame", "id": uid(), "name": "Main", "width": "fill_container", "height": "fill_container", "layout": "vertical", "children": [top_header(b1, b2), body_node]},
        ],
    }

# ==============================================================================
# SEÇÃO 01 (y=100): ACESSO, CADASTRO, INÍCIO, BUSCA, MODAIS & ESTADOS (8 TELAS)
# ==============================================================================

def build_t00a_login():
    return {
        "type": "frame", "id": uid(), "name": "T00A - Portal Institucional e Login (Desktop)", "x": 0, "y": 100, "width": 1440, "height": 900,
        "clip": True, "fill": "$bg-canvas", "cornerRadius": 14, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "children": [
            {"type": "frame", "id": uid(), "name": "Hero Left", "width": 780, "height": 900, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"right": 1}, "strokeAlignment": "inner",
             "padding": [56, 64], "layout": "vertical", "justifyContent": "space_between", "children": [
                 {"type": "frame", "id": uid(), "name": "BrandTop", "gap": 12, "alignItems": "center", "children": [
                     {"type": "frame", "id": uid(), "name": "Mark", "width": 36, "height": 36, "fill": "$brand-blue", "cornerRadius": 8, "justifyContent": "center", "alignItems": "center", "children": [t("BR", size=14, weight="700", fill="#FFFFFF")]},
                     t("BR-ACC Sovereign Intelligence", size=18, weight="700", fill="$ink-primary"),
                     badge("Controle Externo TCU/CGU/TCE", tone="brand"),
                 ]},
                 {"type": "frame", "id": uid(), "name": "Pitch", "width": "fill_container", "layout": "vertical", "gap": 20, "children": [
                     t("Inteligência forense em grafos para auditoria de contratações públicas.", size=32, weight="700", fill="$ink-primary", line_height=1.2, extra={"textGrowth": "fixed-width", "width": "fill_container"}),
                     tw("Plataforma integrada com 86 trilhas de auditoria em Neo4j, parecer jurídico via Graph-RAG (Gemini 3.5) e cruzamento contínuo de bases do PNCP, Receita Federal, CEIS, CNEP e SIAPE.", size=15, fill="$ink-secondary"),
                     {"type": "frame", "id": uid(), "name": "StatsRow", "width": "fill_container", "gap": 14, "children": [
                         kpi_card("Contratos", "1,24M", "PNCP + SIASG", "✔ Ativo", "success"),
                         kpi_card("Trilhas Cypher", "86", "Auditoria contínua", "● Ativas", "brand"),
                         kpi_card("Relatórios CGU", "10.000", "Lakehouse PDF", "✔ Integrado", "success"),
                     ]},
                 ]},
                 {"type": "frame", "id": uid(), "name": "LegalFoot", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                     t("Conformidade estrita LGPD (CPFs mascarados) • Lei nº 14.133/2021", size=12, fill="$ink-muted"),
                     badge("Portal Institucional", tone="default"),
                 ]},
             ]},
            {"type": "frame", "id": uid(), "name": "Auth Right", "width": 660, "height": 900, "fill": "$bg-canvas", "justifyContent": "center", "alignItems": "center", "children": [
                card(name="Login Card", w=420, p=32, gap=16, children=[
                    {"type": "frame", "id": uid(), "name": "AuthTabs", "gap": 16, "children": [
                        t("Entrar na conta", size=16, weight="700", fill="$brand-blue"),
                        t("Criar cadastro", size=16, weight="500", fill="$ink-muted"),
                    ]},
                    tw("Acesse o painel de auditoria com sua credencial funcional ou explore em modo leitura pública.", size=13, fill="$ink-secondary"),
                    field("E-mail institucional", "marcelo.auditor@tcu.gov.br"),
                    field("Senha de acesso", "••••••••••••••••", mono=True),
                    btn("Entrar no workspace de auditoria", variant="primary", icon_name="shield-check", h=44, w="fill_container", f_size=13),
                    btn("Explorar em modo público (Transparência)", variant="outline", icon_name="eye", h=42, w="fill_container", f_size=12),
                ]),
            ]},
        ],
    }

def build_t00b_cadastro():
    """T00B: Tela Completa de Cadastro de Novo Auditor (Register.tsx)"""
    return {
        "type": "frame", "id": uid(), "name": "T00B - Cadastro institucional de auditor Register (Desktop)", "x": 1500, "y": 100, "width": 1440, "height": 900,
        "clip": True, "fill": "$bg-canvas", "cornerRadius": 14, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "justifyContent": "center", "alignItems": "center",
        "children": [
            card(name="RegisterCard 520px", w=520, p=32, gap=14, children=[
                {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    t("Cadastrar credencial de auditor", size=20, weight="700", fill="$ink-primary"),
                    badge("Controle Externo", tone="brand"),
                ]},
                tw("Solicite acesso ao ambiente completo para instaurar dossiês investigativos e acionar pareceres via IA.", size=13, fill="$ink-secondary"),
                field("Nome completo", "Dra. Carla Mendonça Ribeiro"),
                {"type": "frame", "id": uid(), "name": "Row2", "width": "fill_container", "gap": 12, "children": [
                    field("Órgão de lotação", "CGU / Regional SP"),
                    field("Matrícula funcional", "AUD-2026-8841", mono=True),
                ]},
                field("E-mail funcional (.gov.br)", "carla.ribeiro@cgu.gov.br"),
                field("Definir senha forte", "••••••••••••••••", mono=True),
                t("☑ Declaro ciência da política de sigilo fiscal e mascaramento LGPD.", size=12, fill="$ink-secondary"),
                btn("Concluir cadastro e entrar", variant="primary", icon_name="user-plus", h=44, w="fill_container", f_size=13),
                btn("Já possuo conta — Voltar ao Login", variant="outline", h=40, w="fill_container", f_size=12),
            ]),
        ],
    }

def build_t00c_dashboard():
    body = {
        "type": "frame", "id": uid(), "name": "Workspace Dashboard", "width": 1200, "height": 840, "layout": "vertical", "padding": [24, 24], "gap": 18,
        "children": [
            {"type": "frame", "id": uid(), "name": "WelcomeRow", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [
                    t("Bom dia, Dr. Marcelo — Central de Auditoria Contínua", size=22, weight="700", fill="$ink-primary"),
                    t("Acompanhe suas investigações ativas, consultas recentes e alertas gerados na última carga.", size=13, fill="$ink-secondary"),
                ]},
                {"type": "frame", "id": uid(), "name": "Acts", "gap": 10, "children": [
                    btn("Sincronizar fontes", variant="outline", icon_name="refresh-cw", h=38),
                    btn("Ir para Central de Riscos", variant="primary", icon_name="shield-alert", h=38),
                ]},
            ]},
            {"type": "frame", "id": uid(), "name": "KPIs", "width": "fill_container", "gap": 14, "children": [
                kpi_card("Investigações", "4 dossiês", "R$ 67,05M sob análise", "● 2 ativas", "brand"),
                kpi_card("Alertas críticos", "14 contratos", "Cronologia e Conluio", "▲ Urgente", "crit"),
                kpi_card("Empresas alvos", "28 alvos", "Alertas QSA + CEIS", "◆ 6 sancionadas", "warn"),
                kpi_card("Pareceres IA", "19 laudos", "Prontos p/ instrução TCE", "✔ Verificados", "success"),
            ]},
            {"type": "frame", "id": uid(), "name": "DualSection", "width": "fill_container", "gap": 16, "children": [
                card(name="RecentDossiers", p=18, gap=12, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Suas investigações recentes", size=15, weight="700", fill="$ink-primary"),
                        btn("Ver todas", variant="secondary", h=30, f_size=11),
                    ]},
                    card(name="D1", p=12, fill="$bg-subtle", gap=4, children=[
                        {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [
                            t("Operação Fronteira — Conluio Rio Claro", size=13, weight="700", fill="$ink-primary"),
                            badge("▲ Crítico 94", tone="crit"),
                        ]},
                        t("DOSSIE-2026-0042 • 4 contratos anexados • Atualizado há 2h", size=11, fill="$ink-secondary"),
                    ]),
                    card(name="D2", p=12, fill="$bg-subtle", gap=4, children=[
                        {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [
                            t("MEDTECH — Contratos durante CEIS (RJ)", size=13, weight="700", fill="$ink-primary"),
                            badge("✔ Pronto TCE", tone="success"),
                        ]},
                        t("DOSSIE-2026-0039 • Peça acusatória emitida • R$ 8,91M", size=11, fill="$ink-secondary"),
                    ]),
                ]),
                card(name="QuickHistory", p=18, gap=12, children=[
                    t("Empresas e sócios consultados recentemente", size=15, weight="700", fill="$ink-primary"),
                    card(name="H1", p=12, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                        {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "children": [
                            t("CONSTRUTORA ALPHA LTDA", size=13, weight="600", fill="$ink-primary"),
                            t("CNPJ 12.345.678/0001-90 • Salto +3.600%", font="JetBrains Mono", size=11, fill="$ink-muted"),
                        ]},
                        btn("Abrir 360º", variant="outline", h=32, f_size=11),
                    ]),
                    card(name="H2", p=12, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                        {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "children": [
                            t("Carlos Eduardo Silva (Sócio QSA)", size=13, weight="600", fill="$ink-primary"),
                            t("CPF ***.482.918-** • Sócio em 4 licitantes", font="JetBrains Mono", size=11, fill="$ink-muted"),
                        ]},
                        btn("Ver no grafo", variant="outline", h=32, f_size=11),
                    ]),
                ]),
            ]},
        ],
    }
    return desktop_shell("T00C - Painel inicial executivo Dashboard (Desktop)", 3000, 100, "inicio", "Início", "Painel do auditor", body)

def build_t00d_busca():
    body = {
        "type": "frame", "id": uid(), "name": "Workspace Search", "width": 1200, "height": 840, "layout": "vertical", "padding": [24, 24], "gap": 16,
        "children": [
            {"type": "frame", "id": uid(), "name": "SearchHeader", "width": "fill_container", "layout": "vertical", "gap": 12, "children": [
                t("Busca unificada de entidades, sócios e contratos", size=22, weight="700", fill="$ink-primary"),
                card(name="BigSearchBar", p=[0, 16], h=52, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                    {"type": "frame", "id": uid(), "name": "L", "gap": 12, "alignItems": "center", "children": [
                        ic("search", size=18, fill="$brand-blue"),
                        t("CONSTRUTORA ALPHA  ou  12.345.678/0001-90", font="JetBrains Mono", size=14, weight="600", fill="$ink-primary"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "R", "gap": 8, "alignItems": "center", "children": [
                        badge("14ms • Neo4j", tone="success"),
                        btn("Pesquisar", variant="primary", h=36),
                    ]},
                ]),
                {"type": "frame", "id": uid(), "name": "FilterChips", "gap": 8, "children": [
                    badge("Todos (42)", tone="dark"),
                    badge("Empresas / CNPJs (18)", tone="brand"),
                    badge("Sócios / CPFs (9)", tone="default"),
                    badge("Contratos PNCP (11)", tone="default"),
                    badge("Órgãos Públicos (4)", tone="default"),
                ]},
            ]},
            {"type": "frame", "id": uid(), "name": "ResultsList", "width": "fill_container", "layout": "vertical", "gap": 12, "children": [
                card(name="Res1", p=16, fill="$brand-tint", stroke="$brand-blue", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                    {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                        {"type": "frame", "id": uid(), "name": "T", "gap": 10, "alignItems": "center", "children": [
                            t("CONSTRUTORA ALPHA LTDA", size=15, weight="700", fill="$ink-primary"),
                            badge("CNPJ: 12.345.678/0001-90", tone="brand"),
                            badge("▲ Risco 94/100", tone="crit"),
                        ]},
                        t("8 contratos públicos (R$ 20,52M) • Rio Claro (SP) • 3 anomalias ativas", size=12, fill="$ink-secondary"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "Acts", "gap": 8, "children": [
                        btn("Grafo", variant="outline", h=34),
                        btn("Dossiê 360º →", variant="primary", h=34),
                    ]},
                ]),
                card(name="Res2", p=16, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                    {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                        {"type": "frame", "id": uid(), "name": "T", "gap": 10, "alignItems": "center", "children": [
                            t("Carlos Eduardo Silva (Sócio QSA)", size=15, weight="700", fill="$ink-primary"),
                            badge("CPF: ***.482.918-**", tone="default"),
                            badge("◆ Sócio em 4 licitantes", tone="warn"),
                        ]},
                        t("Participa de ALPHA LTDA, BETA ENGENHARIA, GAMA OBRAS e DELTA SERVIÇOS.", size=12, fill="$ink-secondary"),
                    ]},
                    btn("Explorar vínculos →", variant="outline", h=34),
                ]),
                card(name="Res3", p=16, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                    {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                        {"type": "frame", "id": uid(), "name": "T", "gap": 10, "alignItems": "center", "children": [
                            t("Prefeitura Municipal de Rio Claro (SP)", size=15, weight="700", fill="$ink-primary"),
                            badge("IBGE: 3543907", tone="default"),
                        ]},
                        t("412 contratos auditados • R$ 84,2M empenhados • Alta concentração em grupo único.", size=12, fill="$ink-secondary"),
                    ]},
                    btn("Auditar órgão →", variant="outline", h=34),
                ]),
            ]},
        ],
    }
    return desktop_shell("T00D - Busca unificada de entidades Search (Desktop)", 4500, 100, "busca", "Busca unificada", "Empresas, sócios e contratos", body)

def build_t00e_omnibox_atalhos():
    """T00E: Modais CommandPalette (Cmd+K) & Atalhos de Teclado (Shift+?)"""
    return desktop_shell(
        "T00E - Modais Omnibox Cmd+K e Atalhos de teclado (Desktop)", 6000, 100, "riscos", "Atalhos globais", "Paleta de comandos (⌘K)",
        {
            "type": "frame", "id": uid(), "name": "Overlay", "width": 1200, "height": 840, "fill": "#E2E8F0AA", "padding": 28, "gap": 24, "justifyContent": "center", "alignItems": "center",
            "children": [
                card(name="CommandPalette 580px", w=580, p=0, gap=0, extra={"clip": True, "effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 16}, "blur": 36, "color": "#0F172A22"}}, children=[
                    {"type": "frame", "id": uid(), "name": "In", "width": "fill_container", "height": 52, "padding": [0, 16], "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "justifyContent": "space_between", "alignItems": "center", "children": [
                        {"type": "frame", "id": uid(), "name": "L", "gap": 10, "alignItems": "center", "children": [ic("command", size=16, fill="$brand-blue"), t("Ir para Dossiê 360º ou digitar CNPJ...", size=13, fill="$ink-primary")]},
                        badge("⌘K", tone="brand"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "List", "width": "fill_container", "layout": "vertical", "padding": 14, "gap": 8, "children": [
                        t("AÇÕES RÁPIDAS DO AUDITOR", size=10, weight="700", fill="$ink-muted"),
                        card([t("🏢 Abrir Dossiê 360º: CONSTRUTORA ALPHA LTDA", size=12, weight="600", fill="$brand-ink")], p=10, fill="$brand-tint", stroke="$brand-blue"),
                        card([t("🛡️ Ir para Central de Riscos (86 Trilhas)", size=12, fill="$ink-primary")], p=10, fill="$bg-subtle"),
                        card([t("🔄 Sincronizar Bases Oficiais (PNCP / CGU)", size=12, fill="$ink-primary")], p=10, fill="$bg-subtle"),
                    ]},
                ]),
                card(name="KeyboardShortcutsModal 460px", w=460, p=24, gap=12, extra={"effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 16}, "blur": 36, "color": "#0F172A22"}}, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Atalhos de teclado (Auditor PRO)", size=16, weight="700", fill="$ink-primary"),
                        badge("Shift + ?", tone="default"),
                    ]},
                    card(name="K1", p=10, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between"}, children=[t("Abrir busca rápida / comandos", size=12), badge("⌘K / Ctrl+K", tone="brand")]),
                    card(name="K2", p=10, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between"}, children=[t("Navegar linhas da matriz", size=12), badge("↑ / ↓", tone="default")]),
                    card(name="K3", p=10, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between"}, children=[t("Fechar gaveta lateral 560px", size=12), badge("Esc", tone="default")]),
                    card(name="K4", p=10, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between"}, children=[t("Recolher barra lateral", size=12), badge("⌘B", tone="default")]),
                ]),
            ],
        },
    )

def build_t00f_perfil_preferencias():
    """T00F: Minha Conta, Perfil Funcional & Preferências de Usabilidade"""
    body = {
        "type": "frame", "id": uid(), "name": "Workspace Profile", "width": 1200, "height": 840, "layout": "vertical", "padding": [24, 24], "gap": 18,
        "children": [
            t("Minha conta e preferências do auditor", size=22, weight="700", fill="$ink-primary"),
            {"type": "frame", "id": uid(), "name": "Cols", "width": "fill_container", "gap": 18, "children": [
                card(name="ProfileForm", p=24, gap=14, children=[
                    t("Dados funcionais e identificação nos laudos", size=15, weight="700", fill="$ink-primary"),
                    field("Nome exibido nos relatórios PDF", "Dr. Marcelo Almeida"),
                    field("Órgão / Cargo institucional", "Tribunal de Contas da União — Auditor Federal"),
                    field("E-mail de notificações de alertas", "marcelo.auditor@tcu.gov.br"),
                    btn("Salvar alterações de perfil", variant="primary", icon_name="save", h=40),
                ]),
                card(name="PrefsForm", p=24, gap=14, children=[
                    t("Ergonomia e comportamento do sistema", size=15, weight="700", fill="$ink-primary"),
                    card([t("Densidade padrão das tabelas analíticas", size=12, weight="600", fill="$ink-primary"), badge("Confortável (48px)", tone="brand")], p=12, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}),
                    card([t("Tema da interface (Polaridade)", size=12, weight="600", fill="$ink-primary"), badge("✔ Diurno Alto Contraste", tone="success")], p=12, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}),
                    card([t("Notificar novos contratos de empresas monitoradas", size=12, weight="600", fill="$ink-primary"), badge("✔ Ativado", tone="success")], p=12, fill="$bg-subtle", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}),
                    btn("Alterar senha de acesso", variant="outline", icon_name="key", h=40),
                ]),
            ]},
        ],
    }
    return desktop_shell("T00F - Minha conta e preferências do auditor (Desktop)", 7500, 100, "inicio", "Minha conta", "Perfil e preferências", body)

def build_t00g_modal_sincronizar_base():
    """T00G: Modal Sincronizar Base (Fontes + Progresso ao Vivo + Histórico) — zero SHA-256"""
    return desktop_shell(
        "T00G - Modal Sincronizar base de dados DataSyncModal (Desktop)", 9000, 100, "sincronizacao", "Fontes de dados", "Sincronizar bases oficiais",
        {
            "type": "frame", "id": uid(), "name": "ModalBackdrop", "width": 1200, "height": 840, "fill": "#E2E8F0AA", "justifyContent": "center", "alignItems": "center",
            "children": [
                card(name="DataSyncModal 780px", w=780, p=0, gap=0, extra={"clip": True, "effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 16}, "blur": 40, "color": "#0F172A22"}}, children=[
                    {"type": "frame", "id": uid(), "name": "MHead", "width": "fill_container", "padding": [18, 24], "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "justifyContent": "space_between", "alignItems": "center", "children": [
                        {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [
                            t("Sincronizar bases oficiais e ingestão de dados", size=18, weight="700", fill="$ink-primary"),
                            t("Selecione as fontes governamentais para atualizar o grafo de auditoria e acompanhe o progresso.", size=12, fill="$ink-secondary"),
                        ]},
                        btn("Fechar ✕", variant="outline", h=32, f_size=11),
                    ]},
                    {"type": "frame", "id": uid(), "name": "MTabs", "width": "fill_container", "height": 44, "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 24], "gap": 24, "alignItems": "center", "children": [
                        t("1. Fontes oficiais (5)", size=12, weight="700", fill="$brand-blue"),
                        t("2. Progresso ao vivo (68%)", size=12, weight="500", fill="$ink-secondary"),
                        t("3. Histórico de atualizações", size=12, weight="500", fill="$ink-secondary"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "MBody", "width": "fill_container", "layout": "vertical", "padding": 24, "gap": 12, "children": [
                        card(name="SrcPNCP", p=12, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                            {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "children": [t("☑ PNCP — Contratos, Licitações e Termos Aditivos", size=13, weight="600", fill="$ink-primary"), t("Última coleta: Hoje às 06:00 • 1.248.910 registros", size=11, fill="$ink-muted")]},
                            badge("✔ Atualizada", tone="success"),
                        ]),
                        card(name="SrcRFB", p=12, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                            {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "children": [t("☑ Receita Federal — Cadastro CNPJ e Quadro Societário (QSA)", size=13, weight="600", fill="$ink-primary"), t("Última coleta: Ontem às 23:40 • 58.420.110 empresas", size=11, fill="$ink-muted")]},
                            badge("✔ Atualizada", tone="success"),
                        ]),
                        card(name="SrcCEIS", p=12, fill="$brand-tint", stroke="$brand-blue", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                            {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "children": [t("☑ CGU — Sanções CEIS/CNEP e 10.000 Relatórios PDF", size=13, weight="700", fill="$brand-ink"), t("Ingerindo lote 3 de 5 • 14.200 reg/s • Sem erros", size=11, fill="$brand-ink")]},
                            badge("● Sincronizando 68%", tone="brand"),
                        ]),
                        card(name="ProgressBox", p=14, fill="$bg-subtle", gap=8, children=[
                            {"type": "frame", "id": uid(), "name": "PRow", "width": "fill_container", "justifyContent": "space_between", "children": [
                                t("Progresso geral da atualização em lote", size=12, weight="700", fill="$ink-primary"),
                                t("68% concluído (~12s restantes)", font="JetBrains Mono", size=12, weight="700", fill="$brand-blue"),
                            ]},
                            {"type": "frame", "id": uid(), "name": "BarTrack", "width": "fill_container", "height": 10, "fill": "$border-base", "cornerRadius": 999, "children": [
                                {"type": "frame", "id": uid(), "name": "BarFill", "width": 470, "height": 10, "fill": "$brand-blue", "cornerRadius": 999},
                            ]},
                        ]),
                    ]},
                    {"type": "frame", "id": uid(), "name": "MFoot", "width": "fill_container", "padding": [14, 24], "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"top": 1}, "strokeAlignment": "inner", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Log automático por fonte", size=11, fill="$ink-muted"),
                        {"type": "frame", "id": uid(), "name": "Acts", "gap": 10, "children": [
                            btn("Interromper", variant="danger", h=38),
                            btn("Sincronizar bases", variant="primary", icon_name="refresh-cw", h=38),
                        ]},
                    ]},
                ])
            ],
        },
    )

def build_t00h_modais_e_estados():
    """T00H: Modais Recalcular / Metodologia + Estados Especiais (Loading, Erro Neo4j, Empty State)"""
    return desktop_shell(
        "T00H - Modais operacionais e Estados especiais Erro Loading Vazio (Desktop)", 10500, 100, "riscos", "Sistema", "Modais e estados especiais",
        {
            "type": "frame", "id": uid(), "name": "StatesWorkspace", "width": 1200, "height": 840, "layout": "vertical", "padding": 24, "gap": 16,
            "children": [
                t("Modais operacionais e estados especiais da interface (Seção 6 da Especificação)", size=18, weight="700", fill="$ink-primary"),
                # Linha 1: 2 Modais (Recalcular 86 trilhas + Metodologia)
                {"type": "frame", "id": uid(), "name": "RowModals", "width": "fill_container", "gap": 16, "children": [
                    card(name="SnapshotUpdateModal", p=20, gap=10, children=[
                        badge("Modal: SnapshotUpdateModal", tone="brand"),
                        t("Recalcular as 86 trilhas de auditoria?", size=15, weight="700", fill="$ink-primary"),
                        tw("Executa as 86 regras Cypher no Neo4j sobre os dados atualizados (~18s em segundo plano).", size=12, fill="$ink-secondary"),
                        {"type": "frame", "id": uid(), "name": "Acts", "width": "fill_container", "gap": 8, "children": [
                            btn("Cancelar", variant="outline", h=36, w="fill_container"),
                            btn("Confirmar recálculo", variant="primary", h=36, w="fill_container"),
                        ]},
                    ]),
                    card(name="StudyOverviewModal", p=20, gap=10, children=[
                        badge("Modal: StudyOverviewModal", tone="success"),
                        t("Metodologia das 86 trilhas forenses", size=15, weight="700", fill="$ink-primary"),
                        tw("1. Prazos e Cronologia (14) • 2. Conluio Societário (28) • 3. Sanções CEIS, RAIS e Preços (44).", size=12, fill="$ink-secondary"),
                        btn("Fechar guia metodológico", variant="dark", h=36, w="fill_container"),
                    ]),
                ]},
                # Linha 2: 3 Estados Especiais (Loading Skeleton, Erro Neo4j, Empty State)
                {"type": "frame", "id": uid(), "name": "RowStates", "width": "fill_container", "gap": 16, "children": [
                    card(name="LoadingSkeletonState", p=18, gap=10, children=[
                        badge("Estado: Loading Skeleton", tone="default"),
                        t("Carregando matriz analítica...", size=14, weight="600", fill="$ink-secondary"),
                        {"type": "frame", "id": uid(), "name": "Sk1", "width": "fill_container", "height": 22, "fill": "$bg-subtle", "cornerRadius": 6},
                        {"type": "frame", "id": uid(), "name": "Sk2", "width": 220, "height": 18, "fill": "$bg-subtle", "cornerRadius": 6},
                        {"type": "frame", "id": uid(), "name": "Sk3", "width": "fill_container", "height": 42, "fill": "$bg-subtle", "cornerRadius": 6},
                    ]),
                    card(name="ErrorNeo4jState", p=18, fill="$crit-tint", stroke="$crit-ink", gap=10, children=[
                        badge("Estado: Erro de Conexão", tone="crit"),
                        t("Falha temporária ao consultar grafo", size=14, weight="700", fill="$crit-ink"),
                        tw("O banco de grafos está ocupado recalculando índices. Seus filtros foram preservados.", size=12, fill="$crit-ink"),
                        btn("Tentar reconectar agora", variant="danger", icon_name="refresh-cw", h=36, w="fill_container"),
                    ]),
                    card(name="EmptyFilterState", p=18, gap=10, children=[
                        badge("Estado: Filtro sem ocorrências", tone="warn"),
                        t("Nenhum contrato acima de R$ 1B", size=14, weight="700", fill="$ink-primary"),
                        tw("Tente reduzir o teto de filtro de valor ou limpar a busca textual para exibir resultados.", size=12, fill="$ink-secondary"),
                        btn("Limpar todos os filtros", variant="outline", h=36, w="fill_container"),
                    ]),
                ]},
            ],
        },
    )

# ==============================================================================
# SEÇÃO 02 (y=1200): CORE DE AUDITORIA (T01A, T01B, T02A, T02B, T02C, T02D, T02E)
# ==============================================================================

def build_t01a_riscos():
    anomalies = [
        ("TRILHA-01", "▲ Crítico 98/100", "crit", "Conluio societário em licitações", "Fornecedores com sócios, cônjuges ou contador em comum disputando o mesmo certame no PNCP (Súmula 222 TCU).", "38"),
        ("TRILHA-02", "▲ Crítico 96/100", "crit", "Cronologia reversa de contrato", "Assinatura ou empenho celebrado em data anterior à homologação ou publicação do edital no PNCP.", "147.030"),
        ("TRILHA-04", "▲ Crítico 94/100", "crit", "Salto quântico em ano eleitoral", "Empresas recém-abertas com salto de faturamento > 500% em prefeitura única no ano do pleito.", "19"),
        ("TRILHA-12", "◆ Alto 82/100", "warn", "Fracionamento ilícito para dispensa", "Múltiplas dispensas pelo mesmo órgão para o mesmo CNAE burlando o teto do Art. 75 da Lei 14.133/2021.", "64"),
        ("TRILHA-23", "▲ Crítico 91/100", "crit", "Servidor público sócio (SIAPE)", "Cruzamento da folha SIAPE com QSA da Receita Federal identificando agentes públicos contratados.", "11"),
        ("TRILHA-35", "◆ Alto 79/100", "warn", "Empresa de fachada sem funcionários", "Contratos de obras acima de R$ 5M vencidos por CNPJs com zero empregados registrados na RAIS.", "27"),
    ]
    cards = []
    for code, risk, tone, title, desc, count in anomalies:
        cards.append(card(name=f"Card {code}", children=[
            {"type": "frame", "id": uid(), "name": "R1", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [badge(code, tone="brand"), badge(risk, tone=tone)]},
            t(title, size=14, weight="700", fill="$ink-primary"),
            tw(desc, size=12, fill="$ink-secondary"),
            {"type": "frame", "id": uid(), "name": "Footer", "width": "fill_container", "stroke": "$border-light", "strokeWidth": {"top": 1}, "strokeAlignment": "inner",
             "padding": [10, 0, 0, 0], "justifyContent": "space_between", "alignItems": "center", "children": [
                 {"type": "frame", "id": uid(), "name": "Cnt", "gap": 5, "alignItems": "end", "children": [t(count, font="JetBrains Mono", size=15, weight="700", fill="$ink-primary"), t("casos", size=11, fill="$ink-muted")]},
                 btn("Ver ocorrências", variant="secondary", icon_name="arrow-right", h=32, f_size=11),
             ]},
        ]))

    body = {
        "type": "frame", "id": uid(), "name": "Workspace", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 16,
        "children": [
            {"type": "frame", "id": uid(), "name": "Title Bar", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "T", "layout": "vertical", "gap": 2, "children": [
                    t("Central de riscos e triagem forense (UC-01)", size=22, weight="700", fill="$ink-primary"),
                    t("86 tipologias normativas organizadas por gravidade • Clique em qualquer trilha para abrir as ocorrências.", size=13, fill="$ink-secondary"),
                ]},
                {"type": "frame", "id": uid(), "name": "Acts", "gap": 10, "children": [
                    btn("Metodologia", variant="outline", icon_name="book-open", h=38),
                    btn("Teto: R$ 1B", variant="outline", icon_name="sliders-horizontal", h=38),
                    btn("Recalcular", variant="primary", icon_name="refresh-cw", h=38),
                ]},
            ]},
            {"type": "frame", "id": uid(), "name": "KPIs", "width": "fill_container", "gap": 14, "children": [
                kpi_card("Auditados", "1.248.910", "PNCP + SIASG", "✔ Íntegro", "success"),
                kpi_card("Ocorrências", "173.412", "86 trilhas ativas", "▲ 14 críticas", "crit"),
                kpi_card("Volume em risco", "R$ 840,2 M", "Salto +12,4% YoY", "◆ Exposição", "warn"),
                kpi_card("No CEIS / CNEP", "89", "Impedidos ativos", "▲ Art. 156", "crit"),
            ]},
            {"type": "frame", "id": uid(), "name": "Pills", "width": "fill_container", "gap": 8, "children": [
                badge("Todas as 86 trilhas", tone="dark"),
                badge("Prazos e cronologia (147k)", tone="brand"),
                badge("Redes societárias (38)", tone="default"),
                badge("Sanções CEIS/CNEP (89)", tone="default"),
                badge("Aditivos > 25% (14)", tone="default"),
                badge("Dispensas fracionadas (64)", tone="default"),
            ]},
            {"type": "frame", "id": uid(), "name": "Grid1", "width": "fill_container", "gap": 14, "children": cards[:3]},
            {"type": "frame", "id": uid(), "name": "Grid2", "width": "fill_container", "gap": 14, "children": cards[3:6]},
        ],
    }
    return desktop_shell("T01A - Central de riscos e 86 tipologias UC-01 (Desktop)", 0, 1200, "riscos", "Auditoria forense", "Central de riscos (86 trilhas)", body)

def build_t01b_tipologia_detalhe():
    rows = [
        ("001295/2024", "Ministério da Fazenda", "CONSTRUTORA ALPHA LTDA", "-18 dias", "R$ 53.400.000,00", "▲ Crítico 96"),
        ("004812/2024", "Pref. Mun. de Rio Claro (SP)", "BETA ENGENHARIA LTDA", "-12 dias", "R$ 11.200.000,00", "▲ Crítico 92"),
        ("009103/2023", "DNIT Superintendência (MG)", "VIA NORTE ENGENHARIA", "-9 dias", "R$ 34.500.000,00", "▲ Crítico 89"),
        ("002210/2024", "Sec. Estado Educação (BA)", "EDUCA CONSTRUÇÕES S/A", "-6 dias", "R$ 4.890.000,00", "◆ Alto 81"),
        ("007741/2024", "Pref. Mun. de Campinas (SP)", "DELTA SERVIÇOS LTDA", "-4 dias", "R$ 3.120.000,00", "◆ Alto 76"),
    ]
    r_nodes = []
    for cid, org, forn, dias, val, risk in rows:
        r_nodes.append({
            "type": "frame", "id": uid(), "name": f"TR {cid}", "width": "fill_container", "height": 52, "fill": "$bg-surface",
            "stroke": "$border-light", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 16], "justifyContent": "space_between", "alignItems": "center",
            "children": [
                cell(130, [t(cid, font="JetBrains Mono", size=12, weight="700", fill="$brand-ink")]),
                cell(230, [t(org, size=12, weight="500", fill="$ink-secondary")]),
                cell(250, [t(forn, size=12, weight="600", fill="$ink-primary")]),
                cell(130, [t(dias, font="JetBrains Mono", size=12, weight="700", fill="$crit-ink")]),
                cell(150, [t(val, font="JetBrains Mono", size=12, weight="700", fill="$ink-primary")]),
                cell(130, [badge(risk, tone="crit" if "Crítico" in risk else "warn")]),
            ],
        })

    body = {
        "type": "frame", "id": uid(), "name": "Workspace T01B", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 16,
        "children": [
            {"type": "frame", "id": uid(), "name": "TopBar", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                    {"type": "frame", "id": uid(), "name": "R", "gap": 10, "alignItems": "center", "children": [
                        btn("← Voltar", variant="outline", h=32, f_size=11),
                        t("TRILHA-02: Cronologia reversa (Assinatura antes da publicação)", size=18, weight="700", fill="$ink-primary"),
                    ]},
                    t("Contratos formalizados em data anterior à publicação oficial no PNCP (Lei 14.133/2021).", size=12, fill="$ink-secondary"),
                ]},
                btn("Exportar CSV", variant="primary", icon_name="download", h=38),
            ]},
            {"type": "frame", "id": uid(), "name": "FilterRow", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "gap": 8, "children": [
                    badge("Ano: Todos", tone="dark"),
                    badge("Valor mín: > R$ 1M", tone="brand"),
                    badge("Ordenar: Maior valor", tone="default"),
                ]},
                t("147.030 ocorrências mapeadas", font="JetBrains Mono", size=12, fill="$ink-muted"),
            ]},
            card(name="AnomalyDataTable", p=0, gap=0, extra={"clip": True}, children=[
                {"type": "frame", "id": uid(), "name": "TH", "width": "fill_container", "height": 42, "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 16], "justifyContent": "space_between", "alignItems": "center", "children": [
                    cell(130, [t("CONTRATO", size=11, weight="700", fill="$ink-secondary")]),
                    cell(230, [t("ÓRGÃO CONTRATANTE", size=11, weight="700", fill="$ink-secondary")]),
                    cell(250, [t("FORNECEDOR", size=11, weight="700", fill="$ink-secondary")]),
                    cell(130, [t("ANTECEDÊNCIA", size=11, weight="700", fill="$ink-secondary")]),
                    cell(150, [t("VALOR TOTAL", size=11, weight="700", fill="$ink-secondary")]),
                    cell(130, [t("SEVERIDADE", size=11, weight="700", fill="$ink-secondary")]),
                ]},
                *r_nodes,
            ]),
        ],
    }
    return desktop_shell("T01B - Detalhamento da tipologia selecionada UC-01 (Desktop)", 1500, 1200, "riscos", "Central de riscos", "Trilha 02 • Cronologia reversa", body)

def build_t02a_contratos_drawer_ia():
    rows_data = [
        ("001295/2024", "CONSTRUTORA ALPHA LTDA", "Ministério da Fazenda", "R$ 53,40M", "▲ Crítico 96", "crit", True),
        ("CT-45/2024", "CONSTRUTORA ALPHA LTDA", "Pref. Rio Claro (SP)", "R$ 18,42M", "▲ Crítico 94", "crit", False),
        ("CT-12/2024", "MEDTECH PRODUTOS S/A", "Sec. Saúde (RJ)", "R$ 8,91M", "▲ Crítico 88", "crit", False),
        ("CT-89/2023", "VIA NORTE ENGENHARIA", "DNIT Regional (MG)", "R$ 34,50M", "◆ Alto 82", "warn", False),
        ("CT-03/2024", "DELTA SEGURANÇA LTDA", "Pref. Campinas (SP)", "R$ 3,12M", "◆ Alto 75", "warn", False),
        ("CT-77/2024", "ASFALTO BRASIL S/A", "Min. Transportes", "R$ 42,10M", "■ Médio 68", "med", False),
    ]
    t_rows = []
    for cid, forn, org, val, sc, tone, sel in rows_data:
        t_rows.append({
            "type": "frame", "id": uid(), "name": f"Row {cid}", "width": "fill_container", "height": 56,
            "fill": "$brand-tint" if sel else "$bg-surface", "stroke": "$brand-blue" if sel else "$border-light",
            "strokeWidth": 1 if sel else {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 14], "justifyContent": "space_between", "alignItems": "center",
            "children": [
                cell(95, [t(cid, font="JetBrains Mono", size=12, weight="700" if sel else "600", fill="$brand-ink" if sel else "$ink-primary")]),
                cell(210, [t(forn, size=12, weight="600", fill="$ink-primary"), t(org, size=11, fill="$ink-muted")]),
                cell(100, [t(val, font="JetBrains Mono", size=12, weight="700", fill="$ink-primary")]),
                cell(110, [badge(sc, tone=tone)]),
            ],
        })

    split = {
        "type": "frame", "id": uid(), "name": "Split Body", "width": 1200, "height": 840,
        "children": [
            {"type": "frame", "id": uid(), "name": "Table Area", "width": 640, "height": 840, "layout": "vertical", "padding": [20, 20], "gap": 14, "children": [
                {"type": "frame", "id": uid(), "name": "Toolbar", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    {"type": "frame", "id": uid(), "name": "Tabs", "gap": 8, "children": [badge("Contratos de risco (1.248)", tone="dark"), badge("Fornecedores CEIS (89)", tone="default")]},
                    {"type": "frame", "id": uid(), "name": "Acts", "gap": 6, "children": [badge("48px", tone="brand"), badge("36px", tone="default"), btn("CSV", variant="outline", icon_name="download", h=30, f_size=11)]},
                ]},
                card(name="Table Card", p=0, gap=0, extra={"clip": True}, children=[
                    {"type": "frame", "id": uid(), "name": "TH", "width": "fill_container", "height": 40, "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 14], "justifyContent": "space_between", "alignItems": "center", "children": [
                        cell(95, [t("CONTRATO", size=11, weight="700", fill="$ink-secondary")]),
                        cell(210, [t("FORNECEDOR / ÓRGÃO", size=11, weight="700", fill="$ink-secondary")]),
                        cell(100, [t("VALOR", size=11, weight="700", fill="$ink-secondary")]),
                        cell(110, [t("SEVERIDADE", size=11, weight="700", fill="$ink-secondary")]),
                    ]},
                    *t_rows,
                ]),
            ]},
            {"type": "frame", "id": uid(), "name": "Slide-over Drawer 560px", "width": 560, "height": 840, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"left": 1}, "strokeAlignment": "inner", "layout": "vertical", "justifyContent": "space_between", "children": [
                {"type": "frame", "id": uid(), "name": "TopWrap", "width": "fill_container", "layout": "vertical", "children": [
                    {"type": "frame", "id": uid(), "name": "DHeader", "width": "fill_container", "padding": [16, 20], "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "justifyContent": "space_between", "alignItems": "center", "children": [
                        {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                            {"type": "frame", "id": uid(), "name": "R", "gap": 10, "alignItems": "center", "children": [t("Contrato 001295/2024", font="JetBrains Mono", size=16, weight="700", fill="$ink-primary"), badge("▲ Crítico 96/100", tone="crit")]},
                            t("Ministério da Fazenda • R$ 53.400.000,00 • CONSTRUTORA ALPHA", size=12, fill="$ink-secondary"),
                        ]},
                        btn("Fechar", variant="outline", icon_name="x", h=32, f_size=11),
                    ]},
                    {"type": "frame", "id": uid(), "name": "DTabs", "width": "fill_container", "height": 42, "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 20], "gap": 16, "alignItems": "center", "children": [
                        t("1. Visão geral", size=12, weight="500", fill="$ink-secondary"),
                        t("2. Tipologias & TCU", size=12, weight="500", fill="$ink-secondary"),
                        t("3. Parecer técnico IA", size=12, weight="700", fill="$brand-blue"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "DBody", "width": "fill_container", "layout": "vertical", "padding": 20, "gap": 12, "children": [
                        card(name="GeminiBanner", p=12, fill="$brand-tint", stroke="$brand-blue", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                            {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "children": [
                                t("Auditor Virtual Gemini 3.5 Graph-RAG (UC-03)", size=13, weight="700", fill="$brand-ink"),
                                t("Subgrafo analisado em 0.62s • Fundamentação legal ativa", size=11, fill="$brand-ink"),
                            ]},
                            badge("✔ 5 Seções Legais", tone="success"),
                        ]),
                        card(name="Sec1", p=12, gap=4, children=[
                            t("1. Identificação & 2. Idoneidade Antecedente", size=12, weight="700", fill="$ink-primary"),
                            tw("Contratada ALPHA LTDA (12.345.678/0001-90) firmou contrato 18 dias ANTES da publicação oficial do resultado no PNCP.", size=12, fill="$ink-secondary"),
                        ]),
                        card(name="Sec3", p=12, gap=4, children=[
                            t("3. Análise Fática do Grafo & 4. Lei 14.133/2021", size=12, weight="700", fill="$crit-ink"),
                            tw("Disputou contra BETA ENGENHARIA (mesmo contador e cônjuge no QSA). Infringe Art. 14, IV e Art. 94 da Lei 14.133/2021 e Súmula 222 TCU.", size=12, fill="$ink-secondary"),
                        ]),
                        card(name="Sec5", p=12, gap=6, children=[
                            t("5. Entidades citadas (clique para focar no grafo)", size=12, weight="700", fill="$ink-primary"),
                            {"type": "frame", "id": uid(), "name": "Chips", "gap": 8, "children": [badge("ALPHA LTDA", tone="brand"), badge("Carlos Silva (Sócio)", tone="warn"), badge("BETA ENGENHARIA", tone="crit")]},
                        ]),
                    ]},
                ]},
                {"type": "frame", "id": uid(), "name": "DFoot", "width": "fill_container", "padding": [14, 20], "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"top": 1}, "strokeAlignment": "inner", "gap": 10, "children": [
                    btn("Copiar laudo", variant="outline", icon_name="copy", h=40, w="fill_container"),
                    btn("Ver no grafo", variant="primary", icon_name="network", h=40, w="fill_container"),
                    btn("Investigar", variant="dark", icon_name="bookmark", h=40, w="fill_container"),
                ]},
            ]},
        ],
    }
    return desktop_shell("T02A - Matriz contratos + Gaveta Aba 3 Parecer IA (Desktop)", 3000, 1200, "matriz", "Matriz analítica", "Contratos • Aba Parecer IA", split)

def build_t02b_gaveta_abas_1_e_2():
    """T02B: Gaveta Lateral 560px mostrando Abas 1 (Visão Geral/Itens) & Aba 2 (Tipologias e Fundamentação TCU)"""
    split = {
        "type": "frame", "id": uid(), "name": "SplitAbas", "width": 1200, "height": 840, "padding": 24, "gap": 24, "justifyContent": "center",
        "children": [
            # Gaveta 1: Aba 1 Visão Geral (Objeto, Datas, Empenhos)
            card(name="DrawerTab1 VisaoGeral 550px", w=550, h=790, p=0, gap=0, extra={"clip": True, "justifyContent": "space_between"}, children=[
                {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "layout": "vertical", "children": [
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "padding": [16, 20], "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Gaveta Aba 1: Visão Geral & Empenhos", size=15, weight="700", fill="$ink-primary"),
                        badge("001295/2024", tone="brand"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "Tabs", "width": "fill_container", "height": 40, "fill": "$bg-subtle", "padding": [0, 20], "gap": 16, "alignItems": "center", "children": [
                        t("1. Visão geral", size=12, weight="700", fill="$brand-blue"),
                        t("2. Tipologias & TCU", size=12, weight="500", fill="$ink-secondary"),
                        t("3. Parecer IA", size=12, weight="500", fill="$ink-secondary"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "Body", "width": "fill_container", "layout": "vertical", "padding": 20, "gap": 12, "children": [
                        card(name="Obj", p=12, fill="$bg-subtle", gap=4, children=[
                            t("OBJETO CONTRATUAL (PNCP)", size=10, weight="700", fill="$ink-muted"),
                            tw("Contratação de infraestrutura crítica e pavimentação asfáltica com fornecimento de insumos e drenagem pluvial.", size=12, fill="$ink-primary"),
                        ]),
                        {"type": "frame", "id": uid(), "name": "Grid2", "width": "fill_container", "gap": 10, "children": [
                            card([t("DATA ASSINATURA", size=10, fill="$ink-muted"), t("02/02/2024", font="JetBrains Mono", size=13, weight="700", fill="$crit-ink")], p=12),
                            card([t("DATA PUBLICAÇÃO", size=10, fill="$ink-muted"), t("20/02/2024 (+18d)", font="JetBrains Mono", size=13, weight="700", fill="$ink-primary")], p=12),
                        ]},
                        card(name="Itens", p=12, gap=6, children=[
                            t("ITENS LICITADOS E EMPENHOS PRINCIPAIS", size=10, weight="700", fill="$ink-muted"),
                            t("• Item 01: CBUQ Usinado (120.000 t) — R$ 38.200.000,00", font="JetBrains Mono", size=11, fill="$ink-primary"),
                            t("• Item 02: Drenagem Pluvial — R$ 15.200.000,00 (+29% Aditivo)", font="JetBrains Mono", size=11, fill="$crit-ink"),
                        ]),
                    ]},
                ]},
                {"type": "frame", "id": uid(), "name": "F", "width": "fill_container", "padding": [14, 20], "fill": "$bg-subtle", "children": [btn("Abrir ficha 360º da empresa", variant="primary", h=38, w="fill_container")]},
            ]),
            # Gaveta 2: Aba 2 Tipologias & Fundamentação TCU
            card(name="DrawerTab2 LegalBasis 550px", w=550, h=790, p=0, gap=0, extra={"clip": True, "justifyContent": "space_between"}, children=[
                {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "layout": "vertical", "children": [
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "padding": [16, 20], "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Gaveta Aba 2: Tipologias & Súmulas TCU", size=15, weight="700", fill="$ink-primary"),
                        badge("3 anomalias ativas", tone="crit"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "Tabs", "width": "fill_container", "height": 40, "fill": "$bg-subtle", "padding": [0, 20], "gap": 16, "alignItems": "center", "children": [
                        t("1. Visão geral", size=12, weight="500", fill="$ink-secondary"),
                        t("2. Tipologias & TCU", size=12, weight="700", fill="$brand-blue"),
                        t("3. Parecer IA", size=12, weight="500", fill="$ink-secondary"),
                    ]},
                    {"type": "frame", "id": uid(), "name": "Body", "width": "fill_container", "layout": "vertical", "padding": 20, "gap": 12, "children": [
                        card(name="Leg1", p=14, fill="$crit-tint", stroke="$crit-ink", gap=4, children=[
                            t("▲ 1. Cronologia Reversa (Art. 94 Lei 14.133/2021)", size=13, weight="700", fill="$crit-ink"),
                            tw("A eficácia do contrato depende da publicação obrigatória no PNCP no prazo máximo de 20 dias úteis, sendo nula execução prévia sem autorização.", size=12, fill="$crit-ink"),
                        ]),
                        card(name="Leg2", p=14, gap=4, children=[
                            t("◆ 2. Estouro de Aditivos > 25% (Acórdão TCU 1.540/2022)", size=13, weight="700", fill="$warn-ink"),
                            tw("Acréscimo de +29,7% viola o teto legal estrito do Art. 125 da Lei nº 14.133/2021.", size=12, fill="$ink-secondary"),
                        ]),
                        card(name="Leg3", p=14, gap=4, children=[
                            t("⚖️ 3. Súmula TCU nº 222 — Conluio Societário", size=13, weight="700", fill="$brand-ink"),
                            tw("A presença de sócios em comum ou parentesco frustra o caráter competitivo do certame.", size=12, fill="$ink-secondary"),
                        ]),
                    ]},
                ]},
                {"type": "frame", "id": uid(), "name": "F", "width": "fill_container", "padding": [14, 20], "fill": "$bg-subtle", "gap": 10, "children": [
                    btn("Descartar falso positivo", variant="outline", h=38, w="fill_container"),
                    btn("Gerar parecer IA →", variant="primary", h=38, w="fill_container"),
                ]},
            ]),
        ],
    }
    return desktop_shell("T02B - Gaveta 560px Abas Visão Geral e Fundamentação TCU (Desktop)", 4500, 1200, "matriz", "Gaveta de inspeção", "Abas Ficha Técnica e Jurisprudência TCU", split)

def build_t02c_fornecedores_ceis():
    vendors = [
        ("MEDTECH PRODUTOS S/A", "98.765.432/0001-11", "R$ 24,80M", "▲ Impedido CEIS", "crit", True),
        ("VIA NORTE ENGENHARIA", "45.123.890/0001-22", "R$ 34,50M", "▲ Punido CNEP", "crit", False),
        ("CONSTRUTORA ALPHA", "12.345.678/0001-90", "R$ 20,52M", "◆ Sócio SIAPE", "warn", False),
        ("LOGÍSTICA SUL LTDA", "22.333.444/0001-55", "R$ 6,12M", "▲ Impedido TCE", "crit", False),
    ]
    v_rows = []
    for name, cnpj, val, st, tone, sel in vendors:
        v_rows.append({
            "type": "frame", "id": uid(), "name": f"VRow {name}", "width": "fill_container", "height": 58,
            "fill": "$brand-tint" if sel else "$bg-surface", "stroke": "$brand-blue" if sel else "$border-light",
            "strokeWidth": 1 if sel else {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 14], "justifyContent": "space_between", "alignItems": "center",
            "children": [
                cell(240, [t(name, size=12, weight="700" if sel else "600", fill="$ink-primary"), t(cnpj, font="JetBrains Mono", size=11, fill="$ink-muted")]),
                cell(110, [t(val, font="JetBrains Mono", size=12, weight="700", fill="$ink-primary")]),
                cell(150, [badge(st, tone=tone)]),
            ],
        })

    split = {
        "type": "frame", "id": uid(), "name": "Split Vendor", "width": 1200, "height": 840,
        "children": [
            {"type": "frame", "id": uid(), "name": "Vendor Table Area", "width": 640, "height": 840, "layout": "vertical", "padding": [20, 20], "gap": 14, "children": [
                {"type": "frame", "id": uid(), "name": "Toolbar", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    {"type": "frame", "id": uid(), "name": "Tabs", "gap": 8, "children": [badge("Contratos (1.248)", tone="default"), badge("Fornecedores CEIS (89)", tone="dark")]},
                    btn("Fórmula do score", variant="outline", icon_name="info", h=32, f_size=11),
                ]},
                card(name="Vendor Table", p=0, gap=0, extra={"clip": True}, children=[
                    {"type": "frame", "id": uid(), "name": "TH", "width": "fill_container", "height": 40, "fill": "$bg-subtle", "padding": [0, 14], "justifyContent": "space_between", "alignItems": "center", "children": [
                        cell(240, [t("FORNECEDOR / CNPJ", size=11, weight="700", fill="$ink-secondary")]),
                        cell(110, [t("CONTRATADO", size=11, weight="700", fill="$ink-secondary")]),
                        cell(150, [t("SANÇÃO ATIVA", size=11, weight="700", fill="$ink-secondary")]),
                    ]},
                    *v_rows,
                ]),
            ]},
            {"type": "frame", "id": uid(), "name": "CEIS Drawer 560px", "width": 560, "height": 840, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"left": 1}, "strokeAlignment": "inner", "layout": "vertical", "justifyContent": "space_between", "padding": 20, "children": [
                {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "layout": "vertical", "gap": 14, "children": [
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("MEDTECH PRODUTOS HOSP. S/A", size=16, weight="700", fill="$ink-primary"), badge("▲ Impedido no CEIS", tone="crit")]},
                    t("CNPJ: 98.765.432/0001-11 • Cruzamento CEIS / CNEP (UC-06)", font="JetBrains Mono", size=12, fill="$ink-secondary"),
                    card(name="SanctionCard", p=14, fill="$crit-tint", stroke="$crit-ink", gap=6, children=[
                        t("Motivo Fático da Inidoneidade (CGU)", size=13, weight="700", fill="$crit-ink"),
                        tw("Fraude comprovada em pregão eletrônico de medicamentos no Ministério da Saúde (Processo CGU nº 00190.104512/2023).", size=12, fill="$crit-ink"),
                        t("Vigência: 01/08/2023 até 01/08/2028 (ATIVA)", font="JetBrains Mono", size=11, weight="700", fill="$crit-ink"),
                    ]),
                    t("CONTRATOS ASSINADOS NA VIGÊNCIA DA SANÇÃO (ART. 156)", size=10, weight="700", fill="$ink-muted"),
                    card(name="Violation1", p=12, gap=4, children=[
                        {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [t("CT-12/2024 • Sec. Saúde (RJ)", font="JetBrains Mono", size=12, weight="700", fill="$ink-primary"), t("14/03/2024 • R$ 8.910.400,00", font="JetBrains Mono", size=11, fill="$crit-ink")]},
                        t("Celebrado 7 meses após o início da proibição vigente no CEIS.", size=12, fill="$ink-secondary"),
                    ]),
                ]},
                {"type": "frame", "id": uid(), "name": "Acts", "width": "fill_container", "gap": 10, "children": [
                    btn("Abrir Ficha 360º", variant="outline", icon_name="building-2", h=40, w="fill_container"),
                    btn("Anexar ao dossiê", variant="primary", icon_name="folder-plus", h=40, w="fill_container"),
                ]},
            ]},
        ],
    }
    return desktop_shell("T02C - Matriz de fornecedores sancionados CEIS UC-06 (Desktop)", 6000, 1200, "fornecedores", "Fornecedores sancionados", "Cruzamento CEIS / CNEP / TCU", split)

def build_t02d_modais_risco_evidencias():
    """T02D: Modais Analíticos de Risco (VendorInfoModal + VendorAnomalyEvidenceModal + VendorContractsModal)"""
    return desktop_shell(
        "T02D - Modais Fórmula de Score e Evidências por Fornecedor (Desktop)", 7500, 1200, "fornecedores", "Fornecedores", "Critérios de cálculo e evidências",
        {
            "type": "frame", "id": uid(), "name": "DualModals", "width": 1200, "height": 840, "fill": "#E2E8F0AA", "padding": 28, "gap": 24, "justifyContent": "center", "alignItems": "center",
            "children": [
                card(name="VendorInfoModal 480px", w=480, p=24, gap=12, extra={"effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 14}, "blur": 32, "color": "#0F172A1E"}}, children=[
                    badge("Transparência Algorítmica", tone="brand"),
                    t("Como o Score de Risco (0–100) é calculado?", size=16, weight="700", fill="$ink-primary"),
                    tw("O modelo determinístico pondera sanções vigentes, vínculos societários cruzados e desvios contratuais.", size=12, fill="$ink-secondary"),
                    card([t("• Sanção ativa CEIS / CNEP / Inidôneo TCU: +40 pts", size=12, weight="600", fill="$crit-ink"),
                          t("• Conluio societário ou parente SIAPE: +30 pts", size=12, weight="600", fill="$warn-ink"),
                          t("• Cronologia reversa / Aditivos > 25% / RAIS = 0: +30 pts", size=12, fill="$ink-primary")], p=12, fill="$bg-subtle", gap=6),
                    btn("Fechar explicação", variant="dark", h=38, w="fill_container"),
                ]),
                card(name="VendorAnomalyEvidenceModal 580px", w=580, p=24, gap=12, extra={"effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 14}, "blur": 32, "color": "#0F172A1E"}}, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Evidências acumuladas — CONSTRUTORA ALPHA", size=15, weight="700", fill="$ink-primary"),
                        badge("5 trilhas disparadas", tone="crit"),
                    ]},
                    card([t("1. TRILHA-01 (Conluio Societário) — 3 ocorrências em Rio Claro/SP", size=12, weight="600", fill="$crit-ink")], p=10, fill="$crit-tint", stroke="$crit-ink"),
                    card([t("2. TRILHA-04 (Salto Quântico +3.637%) — Pico R$ 18,42M em 2022", size=12, weight="600", fill="$warn-ink")], p=10, fill="$warn-tint", stroke="$warn-ink"),
                    card([t("3. TRILHA-35 (Zero Funcionários RAIS) — Contrato CT-45/2024", size=12, weight="600", fill="$ink-primary")], p=10, fill="$bg-subtle"),
                    btn("Ver todos os 8 contratos da empresa", variant="primary", h=38, w="fill_container"),
                ]),
            ],
        },
    )

def build_t02e_export_csv():
    return desktop_shell(
        "T02E - Exportação forense customizada CSV UC-04 (Desktop)", 9000, 1200, "matriz", "Matriz analítica", "Exportar planilha pericial",
        {
            "type": "frame", "id": uid(), "name": "ModalOverlay", "width": 1200, "height": 840, "fill": "#E2E8F0AA", "justifyContent": "center", "alignItems": "center",
            "children": [
                card(name="Export CSV Modal 620px", w=620, p=24, gap=14, extra={"effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 16}, "blur": 40, "color": "#0F172A22"}}, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                        t("Exportar planilha (CSV / ACL / IDEA)", size=16, weight="700", fill="$ink-primary"),
                        badge("UC-04 • LGPD Ativo", tone="brand"),
                    ]},
                    t("1. COLUNAS INCLUÍDAS NA EXPORTAÇÃO", size=10, weight="700", fill="$ink-muted"),
                    card(name="ColsGrid", p=12, fill="$bg-subtle", gap=6, children=[
                        t("☑ ID Contrato PNCP    ☑ CNPJ Fornecedor    ☑ Razão Social    ☑ CPF Mascarado", size=12, weight="500", fill="$ink-primary"),
                        t("☑ Valor Total (R$)   ☑ Score (0-100)   ☑ Tipologias   ☑ Data/Hora", size=12, weight="500", fill="$ink-primary"),
                    ]),
                    t("2. SEPARADOR DE CAMPOS", size=10, weight="700", fill="$ink-muted"),
                    {"type": "frame", "id": uid(), "name": "Delim", "width": "fill_container", "gap": 10, "children": [
                        badge("✔ Ponto e vírgula ( ; ) — Excel Brasil", tone="brand"),
                        badge("Vírgula ( , ) — Padrão Internacional", tone="default"),
                    ]},
                    t("3. NOTA DE AUDITORIA PARA INSTRUÇÃO PROCESSUAL", size=10, weight="700", fill="$ink-muted"),
                    card([t("Auditoria realizada para instrução do Processo TCU nº 012.345/2026 — Lote 03", size=12, fill="$ink-primary")], name="NoteBox", p=12, fill="$bg-surface"),
                    t("Arquivo: Auditoria_Matriz_Contratos_BRACC_2026-11-19.csv", font="JetBrains Mono", size=11, fill="$ink-muted"),
                    {"type": "frame", "id": uid(), "name": "Foot", "width": "fill_container", "gap": 10, "children": [
                        btn("Cancelar", variant="outline", h=40, w="fill_container"),
                        btn("Baixar planilha CSV", variant="primary", icon_name="download", h=40, w="fill_container"),
                    ]},
                ])
            ],
        },
    )

# ==============================================================================
# SEÇÃO 03 (y=2300): DOSSIÊ 360º (6 ABAS/TELAS) + GRAFO 2D + PADRÕES (9 TELAS)
# ==============================================================================

def company_360_header(active_tab="temporal"):
    tabs = [
        ("temporal", "1. Evolução"),
        ("mapa", "2. Mapa"),
        ("qsa", "3. Sócios QSA"),
        ("contratos", "4. Contratos"),
        ("timeline", "5. Linha do tempo"),
        ("cgu", "6. Relatórios CGU"),
    ]
    tab_nodes = [t(lbl, size=12, weight="700" if tid == active_tab else "500", fill="$brand-blue" if tid == active_tab else "$ink-secondary") for tid, lbl in tabs]
    return [
        card(name="Company Header 360", p=18, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
            {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 6, "children": [
                {"type": "frame", "id": uid(), "name": "R1", "gap": 10, "alignItems": "center", "children": [
                    t("CONSTRUTORA ALPHA LTDA", size=18, weight="700", fill="$ink-primary"),
                    badge("12.345.678/0001-90", tone="brand"),
                    badge("✔ ATIVA (Receita)", tone="success"),
                    badge("▲ Risco 94/100", tone="crit"),
                ]},
                t("Abertura: 12/03/2021 • Capital Social: R$ 50.000,00 • CNAE: 41.20-4-00 • Sede: Rio Claro (SP)", size=12, fill="$ink-secondary"),
            ]},
            {"type": "frame", "id": uid(), "name": "Acts", "gap": 10, "children": [
                btn("Ver no grafo 2D", variant="outline", icon_name="network", h=36),
                btn("+ Criar dossiê", variant="primary", icon_name="folder-plus", h=36),
            ]},
        ]),
        {"type": "frame", "id": uid(), "name": "Company Tabs", "width": "fill_container", "height": 42, "fill": "$bg-surface",
         "cornerRadius": 10, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner", "padding": [0, 18], "gap": 22, "alignItems": "center", "children": tab_nodes},
    ]

def build_t03a_temporal():
    chart_canvas = {
        "type": "frame", "id": uid(), "name": "Vector Line Chart Canvas", "width": 1100, "height": 320, "layout": "none",
        "fill": "$bg-subtle", "cornerRadius": 10, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "children": [
            {"type": "path", "id": uid(), "name": "GridY", "x": 80, "y": 40, "width": 980, "height": 210, "geometry": "M 0 0 L 980 0 M 0 70 L 980 70 M 0 140 L 980 140 M 0 210 L 980 210", "stroke": "#CBD5E1", "strokeWidth": 1},
            {"type": "path", "id": uid(), "name": "Elec2020", "x": 140, "y": 28, "width": 2, "height": 222, "geometry": "M 1 0 L 1 222", "stroke": "#94A3B8", "strokeWidth": 1.5},
            {"type": "path", "id": uid(), "name": "Elec2022", "x": 460, "y": 28, "width": 2, "height": 222, "geometry": "M 1 0 L 1 222", "stroke": "#D97706", "strokeWidth": 2},
            {"type": "path", "id": uid(), "name": "Elec2024", "x": 780, "y": 28, "width": 2, "height": 222, "geometry": "M 1 0 L 1 222", "stroke": "#94A3B8", "strokeWidth": 1.5},
            {"type": "path", "id": uid(), "name": "RevenueArea", "x": 140, "y": 55, "width": 840, "height": 195, "geometry": "M 0 195 L 160 188 L 320 12 L 480 38 L 640 60 L 840 76 L 840 195 Z",
             "fill": {"type": "gradient", "gradientType": "linear", "rotation": 180, "colors": [{"color": "#0284C738", "position": 0}, {"color": "#0284C703", "position": 1}]}},
            {"type": "path", "id": uid(), "name": "RevenueCurve", "x": 140, "y": 55, "width": 840, "height": 195, "geometry": "M 0 195 L 160 188 L 320 12 L 480 38 L 640 60 L 840 76", "stroke": "#0284C7", "strokeWidth": 3},
            {"type": "ellipse", "id": uid(), "name": "Pt2020", "x": 134, "y": 244, "width": 12, "height": 12, "fill": "#64748B", "stroke": "#FFFFFF", "strokeWidth": 2},
            {"type": "ellipse", "id": uid(), "name": "Pt2021", "x": 294, "y": 237, "width": 12, "height": 12, "fill": "#0284C7", "stroke": "#FFFFFF", "strokeWidth": 2},
            {"type": "ellipse", "id": uid(), "name": "Pt2022Peak", "x": 452, "y": 59, "width": 16, "height": 16, "fill": "#EF4444", "stroke": "#FFFFFF", "strokeWidth": 3},
            {"type": "ellipse", "id": uid(), "name": "Pt2023", "x": 614, "y": 85, "width": 12, "height": 12, "fill": "#0284C7", "stroke": "#FFFFFF", "strokeWidth": 2},
            {"type": "ellipse", "id": uid(), "name": "Pt2024", "x": 774, "y": 109, "width": 12, "height": 12, "fill": "#0284C7", "stroke": "#FFFFFF", "strokeWidth": 2},
            {"type": "ellipse", "id": uid(), "name": "Pt2025", "x": 974, "y": 125, "width": 12, "height": 12, "fill": "#0284C7", "stroke": "#FFFFFF", "strokeWidth": 2},
            {"type": "text", "id": uid(), "name": "Ymax", "x": 18, "y": 32, "content": "R$ 20M", "fontFamily": "JetBrains Mono", "fontSize": 11, "fontWeight": "600", "fill": "$ink-secondary"},
            {"type": "text", "id": uid(), "name": "Ymid", "x": 18, "y": 135, "content": "R$ 10M", "fontFamily": "JetBrains Mono", "fontSize": 11, "fontWeight": "500", "fill": "$ink-muted"},
            {"type": "text", "id": uid(), "name": "Yzero", "x": 18, "y": 242, "content": "R$ 0,00", "fontFamily": "JetBrains Mono", "fontSize": 11, "fontWeight": "700", "fill": "$ink-primary"},
            {"type": "text", "id": uid(), "name": "X2020", "x": 110, "y": 272, "content": "2020 (Eleição)", "fontFamily": "JetBrains Mono", "fontSize": 11, "fill": "$ink-muted"},
            {"type": "text", "id": uid(), "name": "X2021", "x": 265, "y": 272, "content": "2021 • R$ 480k", "fontFamily": "JetBrains Mono", "fontSize": 11, "fill": "$ink-secondary"},
            {"type": "text", "id": uid(), "name": "X2022", "x": 418, "y": 272, "content": "2022 • R$ 18,4M", "fontFamily": "JetBrains Mono", "fontSize": 11, "fontWeight": "700", "fill": "$crit-ink"},
            {"type": "text", "id": uid(), "name": "X2023", "x": 582, "y": 272, "content": "2023 • R$ 16,2M", "fontFamily": "JetBrains Mono", "fontSize": 11, "fill": "$ink-primary"},
            {"type": "text", "id": uid(), "name": "X2024", "x": 742, "y": 272, "content": "2024 (Eleição)", "fontFamily": "JetBrains Mono", "fontSize": 11, "fill": "$ink-secondary"},
            {"type": "text", "id": uid(), "name": "X2025", "x": 932, "y": 272, "content": "2025 • R$ 12,1M", "fontFamily": "JetBrains Mono", "fontSize": 11, "fill": "$ink-primary"},
            {"type": "frame", "id": uid(), "name": "Tooltip 2022", "x": 484, "y": 30, "width": 310, "fill": "$bg-surface", "cornerRadius": 8, "stroke": "$crit-ink", "strokeWidth": 1.5, "padding": 12, "layout": "vertical", "gap": 4,
             "children": [t("⚡ Ano Eleitoral 2022 — Salto Quântico", size=12, weight="700", fill="$crit-ink"), tw("Faturamento: R$ 18.420.000,00 (+3.637% YoY)", font="JetBrains Mono", size=11, weight="600", fill="$ink-primary"), tw("Posse de nova gestão em Rio Claro/SP", size=11, fill="$ink-secondary")]},
        ],
    }

    body = {
        "type": "frame", "id": uid(), "name": "Workspace 360 Temporal", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 14,
        "children": [
            *company_360_header("temporal"),
            card(name="Chart Section Card", p=20, gap=12, children=[
                {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [t("Evolução histórica de faturamento público (2020–2026) • UC-12", size=16, weight="700", fill="$ink-primary"), t("Eixo Y ancorado em R$ 0,00 com marcadores tracejados de pleitos eleitorais.", size=12, fill="$ink-secondary")]},
                    badge("▲ Salto quântico detectado (+3.637%)", tone="crit"),
                ]},
                chart_canvas,
            ]),
            {"type": "frame", "id": uid(), "name": "BottomKPIs", "width": "fill_container", "gap": 14, "children": [
                kpi_card("Receita pré-2022", "R$ 480.000", "Baixo porte em 2021", "Histórico regular", "default"),
                kpi_card("Pico eleitoral", "R$ 18.420.000", "368x o Capital Social", "▲ Desproporção", "crit"),
                kpi_card("Equipe na RAIS", "2 vínculos CLT", "Incompatível c/ obra R$ 18M", "▲ Fachada", "crit"),
            ]},
        ],
    }
    return desktop_shell("T03A - Dossiê 360º Evolução temporal UC-12 (Desktop)", 0, 2300, "empresa", "Dossiê 360º empresa", "1. Evolução histórica", body)

def build_t03b_mapa_monopsonio():
    map_canvas = {
        "type": "frame", "id": uid(), "name": "Geo Map Canvas", "width": 540, "height": 330, "layout": "none",
        "fill": "$bg-subtle", "cornerRadius": 10, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "children": [
            {"type": "path", "id": uid(), "name": "MapOutline", "x": 60, "y": 30, "width": 400, "height": 270, "geometry": "M 80 10 L 180 5 L 280 40 L 370 110 L 340 210 L 220 265 L 110 245 L 35 160 L 20 80 Z", "fill": "#FFFFFF", "stroke": "#CBD5E1", "strokeWidth": 2},
            {"type": "path", "id": uid(), "name": "StateDividers", "x": 60, "y": 30, "width": 400, "height": 270, "geometry": "M 130 120 L 290 130 M 200 60 L 195 220", "stroke": "#E2E8F0", "strokeWidth": 1.5},
            {"type": "ellipse", "id": uid(), "name": "CircleRioClaro", "x": 165, "y": 140, "width": 96, "height": 96, "fill": "#EF444428", "stroke": "#EF4444", "strokeWidth": 2.5},
            {"type": "ellipse", "id": uid(), "name": "DotRioClaro", "x": 206, "y": 181, "width": 14, "height": 14, "fill": "#EF4444"},
            {"type": "ellipse", "id": uid(), "name": "CircleAraras", "x": 258, "y": 115, "width": 32, "height": 32, "fill": "#0284C733", "stroke": "#0284C7", "strokeWidth": 2},
            {"type": "ellipse", "id": uid(), "name": "DotAraras", "x": 270, "y": 127, "width": 8, "height": 8, "fill": "#0284C7"},
            {"type": "frame", "id": uid(), "name": "MapTooltip", "x": 255, "y": 182, "width": 265, "fill": "$bg-surface", "cornerRadius": 8, "stroke": "$brand-blue", "strokeWidth": 1.5, "padding": 10, "layout": "vertical", "gap": 3,
             "children": [t("Rio Claro / SP (Selecionado)", size=12, weight="700", fill="$ink-primary"), tw("7 contratos • R$ 18.420.000,00 (89,8%)", font="JetBrains Mono", size=11, weight="600", fill="$crit-ink"), t("Clique filtrou a tabela abaixo", size=10, fill="$brand-ink")]},
        ],
    }

    body = {
        "type": "frame", "id": uid(), "name": "Workspace 360 Mapa", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 14,
        "children": [
            *company_360_header("mapa"),
            {"type": "frame", "id": uid(), "name": "MapGrid", "width": "fill_container", "gap": 16, "children": [
                map_canvas,
                card(name="Concentration Panel", p=18, gap=12, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("Concentração geográfica (UC-13)", size=15, weight="700", fill="$ink-primary"), badge("◆ Monopsônio (89,8%)", tone="warn")]},
                    tw("Mais de 89% de todas as contratações públicas da empresa ocorrem em uma única prefeitura de médio porte.", size=12, fill="$ink-secondary"),
                    card(name="Mun1", p=12, fill="$crit-tint", stroke="$crit-ink", gap=4, children=[
                        {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [t("1. Pref. Mun. de Rio Claro (SP)", size=13, weight="700", fill="$crit-ink"), t("89,8%", font="JetBrains Mono", size=13, weight="700", fill="$crit-ink")]},
                        t("7 contratos • R$ 18.420.000,00 • Filtro ativo abaixo", font="JetBrains Mono", size=11, fill="$crit-ink"),
                    ]),
                    card(name="Mun2", p=12, gap=4, children=[
                        {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [t("2. Pref. Mun. de Araras (SP)", size=13, weight="600", fill="$ink-primary"), t("10,2%", font="JetBrains Mono", size=13, weight="700", fill="$brand-ink")]},
                        t("1 contrato • R$ 2.100.000,00 • Município limítrofe", font="JetBrains Mono", size=11, fill="$ink-secondary"),
                    ]),
                ]),
            ]},
            card(name="FilteredContracts", p=14, gap=8, children=[
                t("Contratos filtrados no município: Rio Claro (SP)", size=13, weight="700", fill="$ink-primary"),
                t("CT-45/2024 (Pavimentação Asfáltica) — R$ 18.420.000,00 — ▲ Risco 94/100 (Aditivo +29,7% acima de 25%)", font="JetBrains Mono", size=12, fill="$ink-secondary"),
            ]),
        ],
    }
    return desktop_shell("T03B - Dossiê 360º Georreferenciamento UC-13 (Desktop)", 1500, 2300, "empresa", "Dossiê 360º empresa", "2. Mapa de contratos", body)

def build_t03c_qsa_societario():
    body = {
        "type": "frame", "id": uid(), "name": "Workspace 360 QSA", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 14,
        "children": [
            *company_360_header("qsa"),
            card(name="QSA Section", p=18, gap=12, children=[
                {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("Quadro de sócios e administradores (QSA Receita Federal • LGPD Mascarado)", size=15, weight="700", fill="$ink-primary"), badge("▲ 2 Sócios com vínculos críticos", tone="crit")]},
                card(name="Socio1", p=14, fill="$bg-subtle", gap=6, children=[
                    {"type": "frame", "id": uid(), "name": "R1", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("Carlos Eduardo Silva — Sócio-Administrador (60%)", size=14, weight="700", fill="$ink-primary"), badge("▲ Sócio simultâneo em +3 concorrentes", tone="crit")]},
                    t("CPF: ***.482.918-** • Entrada: 12/03/2021 • Mesmo contador e endereço fiscal no PNCP", font="JetBrains Mono", size=12, fill="$ink-secondary"),
                ]),
                card(name="Socio2", p=14, fill="$bg-subtle", gap=6, children=[
                    {"type": "frame", "id": uid(), "name": "R2", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("Mariana Santos Silva — Sócia Quotista (40%)", size=14, weight="700", fill="$ink-primary"), badge("▲ Cônjuge de Secretário (SIAPE / PEP)", tone="crit")]},
                    t("CPF: ***.109.838-** • Entrada: 12/03/2021 • Impedimento direto por parentesco (Art. 14 Lei 14.133)", font="JetBrains Mono", size=12, fill="$ink-secondary"),
                ]),
            ]),
            card(name="Participacoes", p=18, gap=10, children=[
                t("Outras empresas controladas pelo mesmo grupo societário", size=14, weight="700", fill="$ink-primary"),
                card([t("BETA ENGENHARIA LTDA (44.556.778/0001-01) — Disputou 6 licitações contra ALPHA LTDA em Rio Claro/SP", size=12, weight="600", fill="$ink-primary")], p=12, fill="$bg-subtle"),
                card([t("GAMA TERRAPLANAGEM LTDA (77.889.900/0001-33) — Subcontratada recorrente em obras viárias", size=12, weight="600", fill="$ink-primary")], p=12, fill="$bg-subtle"),
            ]),
        ],
    }
    return desktop_shell("T03C - Dossiê 360º Quadro societário QSA UC-11 (Desktop)", 3000, 2300, "empresa", "Dossiê 360º empresa", "3. Quadro societário QSA", body)

def build_t03d_contratos_aditivos():
    rows = [
        ("CT-45/2024", "Pref. Rio Claro (SP)", "Concorrência 03/2024", "R$ 14.200.000", "+ R$ 4.220.000 (+29,7%)", "▲ Estouro > 25%", "crit"),
        ("CT-91/2024", "Pref. Araras (SP)", "Dispensa Art. 75", "R$ 2.100.000", "R$ 0,00 (0%)", "◆ Dispensa atípica", "warn"),
        ("CT-18/2023", "Pref. Rio Claro (SP)", "Pregão 11/2023", "R$ 3.800.000", "+ R$ 420.000 (+11%)", "■ Regular", "default"),
        ("CT-04/2022", "Pref. Rio Claro (SP)", "Tomada Preços 01/22", "R$ 12.100.000", "+ R$ 2.900.000 (+24%)", "▲ Cronologia reversa", "crit"),
    ]
    r_nodes = []
    for cid, org, mod, orig, adit, st, tone in rows:
        r_nodes.append({
            "type": "frame", "id": uid(), "name": f"ERow {cid}", "width": "fill_container", "height": 54, "fill": "$bg-surface",
            "stroke": "$border-light", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 16], "justifyContent": "space_between", "alignItems": "center",
            "children": [
                cell(110, [t(cid, font="JetBrains Mono", size=12, weight="700", fill="$brand-ink")]),
                cell(180, [t(org, size=12, weight="500", fill="$ink-primary")]),
                cell(170, [t(mod, size=12, fill="$ink-secondary")]),
                cell(130, [t(orig, font="JetBrains Mono", size=12, weight="600", fill="$ink-primary")]),
                cell(190, [t(adit, font="JetBrains Mono", size=12, weight="700", fill="$crit-ink" if tone == "crit" else "$ink-secondary")]),
                cell(160, [badge(st, tone=tone)]),
            ],
        })

    body = {
        "type": "frame", "id": uid(), "name": "Workspace 360 Contratos", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 14,
        "children": [
            *company_360_header("contratos"),
            card(name="CompanyContractsTable", p=0, gap=0, extra={"clip": True}, children=[
                {"type": "frame", "id": uid(), "name": "TH", "width": "fill_container", "height": 42, "fill": "$bg-subtle", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 16], "justifyContent": "space_between", "alignItems": "center", "children": [
                    cell(110, [t("CONTRATO", size=11, weight="700", fill="$ink-secondary")]),
                    cell(180, [t("ÓRGÃO CONTRATANTE", size=11, weight="700", fill="$ink-secondary")]),
                    cell(170, [t("MODALIDADE", size=11, weight="700", fill="$ink-secondary")]),
                    cell(130, [t("VALOR INICIAL", size=11, weight="700", fill="$ink-secondary")]),
                    cell(190, [t("TERMOS ADITIVOS", size=11, weight="700", fill="$ink-secondary")]),
                    cell(160, [t("ACHADO FORENSE", size=11, weight="700", fill="$ink-secondary")]),
                ]},
                *r_nodes,
            ]),
        ],
    }
    return desktop_shell("T03D - Dossiê 360º Contratos e aditivos UC-11 (Desktop)", 4500, 2300, "empresa", "Dossiê 360º empresa", "4. Histórico de contratos", body)

def build_t03e_timeline_corporativa():
    """T03E: Aba 5 de T03 — Linha do Tempo Corporativa Unificada (TimelineView.tsx)"""
    events = [
        ("12/03/2021", "Receita Federal", "Abertura da empresa CONSTRUTORA ALPHA LTDA com capital social de R$ 50.000,00.", "default"),
        ("04/06/2022", "TSE / Prestação Contas", "Sócio Carlos Silva realiza doação eleitoral de R$ 45.000,00 para campanha municipal.", "warn"),
        ("19/10/2022", "PNCP • Rio Claro/SP", "Vence primeira licitação milionária: R$ 18.420.000,00 (Salto Quântico +3.637%).", "crit"),
        ("02/02/2024", "PNCP • Min. Fazenda", "Assina contrato CT-001295/2024 de R$ 53,4M 18 dias antes da publicação (Cronologia Reversa).", "crit"),
        ("15/08/2024", "CGU • Relatório Auditoria", "Citada no Relatório de Auditoria CGU nº 2024-0891 por conluio com BETA ENGENHARIA.", "crit"),
    ]
    e_nodes = []
    for dt, org, desc, tone in events:
        e_nodes.append(card(name=f"Evt {dt}", p=14, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
            {"type": "frame", "id": uid(), "name": "L", "gap": 14, "alignItems": "center", "children": [
                badge(dt, tone=tone),
                {"type": "frame", "id": uid(), "name": "M", "layout": "vertical", "gap": 2, "children": [
                    t(org, size=11, weight="700", fill="$brand-ink"),
                    t(desc, size=13, weight="500", fill="$ink-primary"),
                ]},
            ]},
            btn("Ver evidência", variant="outline", h=30, f_size=11),
        ]))

    body = {
        "type": "frame", "id": uid(), "name": "Workspace 360 Timeline", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 14,
        "children": [
            *company_360_header("timeline"),
            card(name="TimelineSection", p=20, gap=12, children=[
                {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    t("Linha do tempo corporativa unificada (2021–2024)", size=15, weight="700", fill="$ink-primary"),
                    badge("5 eventos críticos correlacionados", tone="crit"),
                ]},
                *e_nodes,
            ]),
        ],
    }
    return desktop_shell("T03E - Dossiê 360º Linha do tempo corporativa TimelineView (Desktop)", 6000, 2300, "empresa", "Dossiê 360º empresa", "5. Linha do tempo unificada", body)

def build_t03f_cgu_lakehouse():
    """T03F: Aba 6 de T03 — Cruzamento com os 10.000 Relatórios PDF da CGU (CGU Lakehouse + Grounding Literal)"""
    body = {
        "type": "frame", "id": uid(), "name": "Workspace 360 CGU", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 14,
        "children": [
            *company_360_header("cgu"),
            card(name="CGUBanner", p=16, fill="$brand-tint", stroke="$brand-blue", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [
                    t("Acervo CGU Lakehouse (10.000 Relatórios PDF estruturados com IA)", size=14, weight="700", fill="$brand-ink"),
                    t("2 relatórios oficiais da Controladoria-Geral da União citam diretamente este CNPJ ou seus sócios.", size=12, fill="$brand-ink"),
                ]},
                badge("✔ 100% Verificado no PDF Original", tone="success"),
            ]),
            card(name="CGU1", p=18, gap=10, children=[
                {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    t("Relatório de Auditoria CGU nº 2024-0891 • Secretaria Municipal de Obras (Rio Claro/SP)", size=14, weight="700", fill="$ink-primary"),
                    badge("Prejuízo Apontado: R$ 4.220.000,00", tone="crit"),
                ]},
                card(name="Quote", p=12, fill="$bg-subtle", gap=4, children=[
                    t("TRECHO LITERAL EXTRAÍDO DA PÁGINA 14 DO PDF ORIGINAL:", size=10, weight="700", fill="$ink-muted"),
                    tw("\"Verificou-se que a empresa CONSTRUTORA ALPHA LTDA (CNPJ 12.345.678/0001-90) celebrou aditivos acima do limite legal de 25%, enquanto mantinha vínculo societário oculto com a licitante concorrente BETA ENGENHARIA.\"", size=12, fill="$ink-primary"),
                ]),
                {"type": "frame", "id": uid(), "name": "Foot", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    badge("Tipologias CGU: Sobrepreço • Conluio • Aditivos > 25%", tone="warn"),
                    btn("Abrir PDF original da CGU ↗", variant="primary", icon_name="file-text", h=34),
                ]},
            ]),
        ],
    }
    return desktop_shell("T03F - Dossiê 360º Cruzamento com Relatórios CGU Lakehouse (Desktop)", 7500, 2300, "empresa", "Dossiê 360º empresa", "6. Relatórios oficiais CGU", body)

def build_t04a_grafo():
    graph_canvas = {
        "type": "frame", "id": uid(), "name": "Graph 2D Viewport Daylight", "width": 800, "height": 680, "layout": "none",
        "fill": "$bg-surface", "cornerRadius": 12, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "children": [
            {"type": "path", "id": uid(), "name": "Edge1", "x": 180, "y": 130, "width": 200, "height": 170, "geometry": "M 200 170 L 0 0", "stroke": "#D97706", "strokeWidth": 2.5},
            {"type": "path", "id": uid(), "name": "Edge2", "x": 380, "y": 130, "width": 210, "height": 170, "geometry": "M 0 170 L 210 0", "stroke": "#EF4444", "strokeWidth": 2.5},
            {"type": "path", "id": uid(), "name": "Edge3", "x": 180, "y": 130, "width": 410, "height": 2, "geometry": "M 0 1 L 410 1", "stroke": "#D97706", "strokeWidth": 2},
            {"type": "path", "id": uid(), "name": "Edge4", "x": 380, "y": 300, "width": 2, "height": 190, "geometry": "M 1 0 L 1 190", "stroke": "#0284C7", "strokeWidth": 3},
            {"type": "path", "id": uid(), "name": "Edge5", "x": 160, "y": 300, "width": 220, "height": 140, "geometry": "M 220 0 L 0 140", "stroke": "#94A3B8", "strokeWidth": 2},
            {"type": "ellipse", "id": uid(), "name": "NodeAlpha", "x": 330, "y": 250, "width": 100, "height": 100, "fill": "#F0F9FF", "stroke": "#0284C7", "strokeWidth": 3.5},
            {"type": "text", "id": uid(), "name": "LblAlpha", "x": 342, "y": 288, "content": "ALPHA LTDA", "fontFamily": "Plus Jakarta Sans", "fontSize": 12, "fontWeight": "700", "fill": "$brand-ink"},
            {"type": "text", "id": uid(), "name": "SubAlpha", "x": 344, "y": 305, "content": "Alvo Central", "fontFamily": "JetBrains Mono", "fontSize": 10, "fill": "$brand-blue"},
            {"type": "ellipse", "id": uid(), "name": "NodeSocio", "x": 140, "y": 90, "width": 84, "height": 84, "fill": "#FEF3C7", "stroke": "#D97706", "strokeWidth": 2.5},
            {"type": "text", "id": uid(), "name": "LblSocio", "x": 148, "y": 125, "content": "Carlos Silva", "fontFamily": "Plus Jakarta Sans", "fontSize": 11, "fontWeight": "700", "fill": "$warn-ink"},
            {"type": "ellipse", "id": uid(), "name": "NodeBeta", "x": 548, "y": 90, "width": 86, "height": 86, "fill": "#FEE2E2", "stroke": "#EF4444", "strokeWidth": 2.5},
            {"type": "text", "id": uid(), "name": "LblBeta", "x": 556, "y": 125, "content": "BETA ENG.", "fontFamily": "Plus Jakarta Sans", "fontSize": 11, "fontWeight": "700", "fill": "$crit-ink"},
            {"type": "frame", "id": uid(), "name": "NodeContrato", "x": 325, "y": 480, "width": 110, "height": 58, "fill": "$bg-subtle", "cornerRadius": 8, "stroke": "#475569", "strokeWidth": 2,
             "layout": "vertical", "justifyContent": "center", "alignItems": "center", "children": [t("CT-45/2024", font="JetBrains Mono", size=11, weight="700", fill="$ink-primary"), t("R$ 18,42M", font="JetBrains Mono", size=10, fill="$ink-secondary")]},
            {"type": "ellipse", "id": uid(), "name": "NodeCEIS", "x": 120, "y": 415, "width": 78, "height": 78, "fill": "#FEE2E2", "stroke": "#EF4444", "strokeWidth": 2},
            {"type": "text", "id": uid(), "name": "LblCEIS", "x": 135, "y": 448, "content": "Súmula 222", "fontFamily": "Plus Jakarta Sans", "fontSize": 10, "fontWeight": "700", "fill": "$crit-ink"},
            {"type": "frame", "id": uid(), "name": "EdgeTooltip", "x": 295, "y": 98, "width": 230, "fill": "$bg-surface", "cornerRadius": 8, "stroke": "$warn-ink", "strokeWidth": 1.5, "padding": 10, "layout": "vertical", "gap": 2,
             "children": [t("Aresta: SOCIO_EM_COMUM", font="JetBrains Mono", size=10, weight="700", fill="$warn-ink"), t("60% cotas + vínculo conjugal", size=11, fill="$ink-secondary")]},
        ],
    }

    split = {
        "type": "frame", "id": uid(), "name": "Split Graph", "width": 1200, "height": 840,
        "children": [
            {"type": "frame", "id": uid(), "name": "Left Canvas Area", "width": 840, "height": 840, "layout": "vertical", "padding": 20, "gap": 12, "children": [
                {"type": "frame", "id": uid(), "name": "GTools", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    {"type": "frame", "id": uid(), "name": "L", "gap": 8, "children": [badge("Profundidade: 2º Grau", tone="dark"), badge("18 nós • 24 arestas", tone="default"), badge("▲ Triângulo de colusão", tone="crit")]},
                    btn("Salvar captura da rede (PNG)", variant="primary", icon_name="camera", h=36, f_size=11),
                ]},
                graph_canvas,
                {"type": "frame", "id": uid(), "name": "GFoot", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                    t("Legenda: 🔵 Empresa Alvo  |  🟡 Sócio QSA  |  🔴 Concorrente/Sanção  |  ⬜ Contrato PNCP", size=11, fill="$ink-secondary"),
                    badge("Zoom 100% • Centralizar", tone="default"),
                ]},
            ]},
            {"type": "frame", "id": uid(), "name": "Graph Inspector", "width": 360, "height": 840, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"left": 1}, "strokeAlignment": "inner", "padding": 20, "layout": "vertical", "justifyContent": "space_between", "children": [
                {"type": "frame", "id": uid(), "name": "Top", "width": "fill_container", "layout": "vertical", "gap": 14, "children": [
                    t("Inspetor topológico (UC-05)", size=16, weight="700", fill="$ink-primary"),
                    badge("▲ Probabilidade de fraude: 98,4%", tone="crit"),
                    card(name="Ev1", p=12, fill="$bg-subtle", gap=4, children=[t("1. Sócio expandido em 2º grau", size=13, weight="700", fill="$ink-primary"), tw("Ao expandir Carlos Silva, revelou-se participação simultânea em BETA ENGENHARIA.", size=12, fill="$ink-secondary")]),
                    card(name="Ev2", p=12, fill="$bg-subtle", gap=4, children=[t("2. Cobertura de lances no PNCP", size=13, weight="700", fill="$ink-primary"), tw("Propostas enviadas com diferença de 14s e margem fixa de 0,2%.", size=12, fill="$ink-secondary")]),
                ]},
                btn("Anexar evidência ao dossiê", variant="primary", icon_name="folder-plus", h=42, w="fill_container"),
            ]},
        ],
    }
    return desktop_shell("T04A - Grafo 2D de conluio e inspetor forense UC-05 (Desktop)", 9000, 2300, "grafo", "Grafo interativo 2D", "Rede de conluio societário", split)

def build_t04b_grafo_contexto_fallback():
    """T04B: Grafo Avançado — Menu Contexto Nó (ContextMenu), Detalhe Aresta (EdgeDetail), Minimapa & Fallback IA Offline"""
    body = {
        "type": "frame", "id": uid(), "name": "Workspace Graph Adv", "width": 1200, "height": 840, "padding": 24, "gap": 20, "layout": "vertical",
        "children": [
            t("Controles avançados do Grafo 2D (ContextMenu, EdgeDetail, Minimapa) e Modo Fallback Offline (UC-03)", size=17, weight="700", fill="$ink-primary"),
            {"type": "frame", "id": uid(), "name": "Row3", "width": "fill_container", "gap": 18, "children": [
                # Menu de Contexto (Botão direito no nó)
                card(name="ContextMenu Card", p=16, gap=8, children=[
                    badge("Menu Contexto (Botão Direito)", tone="brand"),
                    t("Nó: Carlos Eduardo Silva", size=13, weight="700", fill="$ink-primary"),
                    card([t("⊕ Expandir vizinhos (+1 salto)", size=12, weight="600", fill="$brand-ink")], p=10, fill="$brand-tint"),
                    card([t("🏢 Abrir Dossiê 360º deste nó", size=12, fill="$ink-primary")], p=10, fill="$bg-subtle"),
                    card([t("📌 Fixar nó na tela / Ocultar outros", size=12, fill="$ink-primary")], p=10, fill="$bg-subtle"),
                    card([t("👁️ Ocultar nó da visualização", size=12, fill="$ink-secondary")], p=10, fill="$bg-subtle"),
                ]),
                # EdgeDetail (Clique na conexão)
                card(name="EdgeDetail Card", p=16, gap=8, children=[
                    badge("Detalhe de Aresta (EdgeDetail)", tone="warn"),
                    t("ALPHA LTDA  ➔  BETA ENGENHARIA", font="JetBrains Mono", size=12, weight="700", fill="$ink-primary"),
                    card([t("Tipo: MESMO_ENDERECO_E_CONTADOR", font="JetBrains Mono", size=11, weight="600", fill="$warn-ink"), tw("Rua das Acácias, 450, Rio Claro/SP • Mesmo CRC contábil no PNCP.", size=12, fill="$ink-secondary")], p=12, fill="$warn-tint", stroke="$warn-ink", gap=4),
                    t("Minimapa de Navegação (GraphMinimap):", size=12, weight="700", fill="$ink-primary"),
                    card([tw("Viewport: 18/18 nós visíveis • Coordenadas [x: 420, y: 180]", font="JetBrains Mono", size=11, fill="$ink-muted")], p=14, fill="$bg-subtle"),
                ]),
                # Modo Offline / Fallback Determinístico UC-03
                card(name="FallbackOfflineCard", p=16, gap=8, children=[
                    badge("UC-03 Alternativo: Modo Offline IA", tone="default"),
                    t("Motor Heurístico Determinístico Local", size=14, weight="700", fill="$ink-primary"),
                    tw("Caso a chave do Gemini esteja offline, o backend emite parecer instantâneo em < 0.05s baseado nas regras Cypher sem erro 500.", size=12, fill="$ink-secondary"),
                    card([t("✔ Parecer Preliminar Emitido (0.04s)", size=12, weight="700", fill="$success-ink"), tw("Detectadas TRILHA-01 (Conluio) e TRILHA-04 (Salto 36x). Recomenda-se auditoria presencial.", size=11, fill="$success-ink")], p=12, fill="$success-tint", stroke="$success-ink", gap=4),
                ]),
            ]},
        ],
    }
    return desktop_shell("T04B - Grafo 2D Menu Contexto, Aresta e Fallback Offline IA (Desktop)", 10500, 2300, "grafo", "Grafo avançado", "Menu de contexto e modo offline", body)

def build_t04c_padroes_baseline():
    body = {
        "type": "frame", "id": uid(), "name": "Workspace Patterns Baseline", "width": 1200, "height": 840, "layout": "vertical", "padding": [24, 24], "gap": 16,
        "children": [
            {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [
                    t("Padrões estruturais em grafo & baseline paramétrico de preços", size=22, weight="700", fill="$ink-primary"),
                    t("Comparativo estatístico contra pares setoriais e algoritmos de clusterização (Louvain / Centralidade).", size=13, fill="$ink-secondary"),
                ]},
                btn("Executar varredura", variant="primary", icon_name="radar", h=38),
            ]},
            {"type": "frame", "id": uid(), "name": "KPIs", "width": "fill_container", "gap": 14, "children": [
                kpi_card("Clusters Louvain", "7 grupos", "29 empresas interligadas", "▲ Alta coesão", "crit"),
                kpi_card("Operadores ponte", "4 sócios", "Conectam 3+ prefeituras", "◆ Hubs", "warn"),
                kpi_card("Desvio SINAPI", "+42,8%", "Contrato CT-45/2024", "▲ Sobrepreço", "crit"),
            ]},
            {"type": "frame", "id": uid(), "name": "Grid", "width": "fill_container", "gap": 16, "children": [
                card(name="PatternsCol", p=18, gap=12, children=[
                    t("Padrões topológicos detectados (Patterns)", size=15, weight="700", fill="$ink-primary"),
                    card([{"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [t("Triângulo Licitatório (Cartel de 3 empresas)", size=13, weight="700", fill="$crit-ink"), badge("▲ Ativo", tone="crit")]}, tw("ALPHA, BETA e GAMA alternam vitórias em 14 pregões municipais (Rotação Temporal Carrossel).", size=12, fill="$ink-secondary")], p=12, fill="$bg-subtle", gap=4),
                    card([{"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [t("Doação Eleitoral vs Contratação", size=13, weight="700", fill="$warn-ink"), badge("◆ Suspeita", tone="warn")]}, tw("Sócio realizou doação de campanha e venceu contrato 4 meses após posse.", size=12, fill="$ink-secondary")], p=12, fill="$bg-subtle", gap=4),
                ]),
                card(name="BaselineCol", p=18, gap=12, children=[
                    t("Comparativo de Baseline Paramétrico (Peças/m² CBUQ)", size=15, weight="700", fill="$ink-primary"),
                    card([t("Mediana histórica estadual (412 licitações): R$ 68,50 / m²", font="JetBrains Mono", size=12, weight="600", fill="$success-ink"), t("Preço contratado ALPHA LTDA (CT-45/2024): R$ 97,80 / m² (+42,8%)", font="JetBrains Mono", size=12, weight="700", fill="$crit-ink")], p=12, fill="$crit-tint", stroke="$crit-ink", gap=6),
                    tw("Exposição estimada acima da faixa de referência (Z-Score = 3,42 desvios-padrão): R$ 4.220.000,00.", size=12, fill="$ink-secondary"),
                ]),
            ]},
        ],
    }
    return desktop_shell("T04C - Padrões estruturais e baseline comparativo (Desktop)", 12000, 2300, "padroes", "Padrões e baseline", "Clusters e desvio paramétrico", body)

# ==============================================================================
# SEÇÃO 04 (y=3400): INVESTIGAÇÕES, MODAIS, ALERTAS WATCHLIST & LINK PÚBLICO (5 TELAS)
# ==============================================================================

def build_t05a_kanban():
    col_data = [
        ("● TRIAGEM INICIAL (1)", "brand", [("DOSSIE-2026-0045", "◆ Alto 82", "warn", "Fracionamento Pref. Campinas (SP)", "3 dispensas consecutivas • R$ 3,12M", "Em triagem")]),
        ("● EM INSTRUÇÃO (2)", "primary", [("DOSSIE-2026-0042", "▲ Crítico 94", "crit", "Operação Fronteira — Rio Claro", "4 contratos • 2 empresas • R$ 20,52M", "3 evidências juntadas"), ("DOSSIE-2026-0043", "▲ Crítico 91", "crit", "Servidor SIAPE Sócio Oculto (MG)", "Vínculo direto DNIT • R$ 34,50M", "Aguardando parecer")]),
        ("✔ CONCLUÍDO P/ TCE (1)", "success", [("DOSSIE-2026-0039", "▲ Crítico 98", "crit", "MEDTECH — Contrato no CEIS (RJ)", "Peça PDF emitida • R$ 8,91M", "Encaminhado ao MPF")]),
    ]
    cols = []
    for title, tone, items in col_data:
        c_cards = []
        for did, risk, rtone, dtitle, dsub, dfoot in items:
            c_cards.append(card(name=f"Case {did}", p=14, gap=8, children=[
                {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t(did, font="JetBrains Mono", size=11, weight="700", fill="$brand-ink"), badge(risk, tone=rtone)]},
                t(dtitle, size=13, weight="700", fill="$ink-primary"),
                t(dsub, size=12, fill="$ink-secondary"),
                badge(dfoot, tone="default"),
            ]))
        cols.append({"type": "frame", "id": uid(), "name": f"Col {title}", "width": "fill_container", "fill": "$bg-subtle", "cornerRadius": 12, "padding": 14, "layout": "vertical", "gap": 12, "children": [badge(title, tone=tone), *c_cards]})

    body = {
        "type": "frame", "id": uid(), "name": "Workspace T05A", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 16,
        "children": [
            {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [t("Central de investigações e dossiês periciais (UC-08)", size=22, weight="700", fill="$ink-primary"), t("Ciclo de vida formal: Triagem ➔ Em Instrução ➔ Evidências Juntadas ➔ Peça Acusatória TCE/MPF.", size=13, fill="$ink-secondary")]},
                btn("+ Criar novo dossiê", variant="primary", icon_name="folder-plus", h=40),
            ]},
            {"type": "frame", "id": uid(), "name": "KanbanGrid", "width": "fill_container", "gap": 14, "children": cols},
        ],
    }
    return desktop_shell("T05A - Central de investigações Kanban UC-08 (Desktop)", 0, 3400, "investigacoes", "Investigações", "Painel Kanban de dossiês", body)

def build_t05b_modais_novo_dossie_confirmacao():
    """T05B: Modal Criar Novo Dossiê (UC-08) + Modal Confirmação de Arquivamento/Exclusão (Seção 7)"""
    return desktop_shell(
        "T05B - Modais Criar Novo Dossiê e Confirmação Segura (Desktop)", 1500, 3400, "investigacoes", "Investigações", "Criação e confirmação segura",
        {
            "type": "frame", "id": uid(), "name": "Overlay", "width": 1200, "height": 840, "fill": "#E2E8F0AA", "padding": 28, "gap": 24, "justifyContent": "center", "alignItems": "center",
            "children": [
                card(name="ModalNovoDossie 540px", w=540, p=24, gap=14, extra={"effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 16}, "blur": 36, "color": "#0F172A22"}}, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("Instaurar novo dossiê investigativo (UC-08)", size=16, weight="700", fill="$ink-primary"), badge("ID Auto: 2026-0046", tone="brand")]},
                    field("Título do caso investigativo", "Operação Fronteira — Transporte Escolar Município X"),
                    field("Órgão público auditado", "Prefeitura Municipal de Rio Claro (SP)"),
                    {"type": "frame", "id": uid(), "name": "Prio", "width": "fill_container", "gap": 8, "children": [badge("▲ Crítica", tone="crit"), badge("◆ Alta", tone="default"), badge("■ Média", tone="default")]},
                    field("Hipótese investigativa inicial", "Possível conluio entre 3 empresas com sócio familiar em comum."),
                    {"type": "frame", "id": uid(), "name": "Acts", "width": "fill_container", "gap": 10, "children": [btn("Cancelar", variant="outline", h=40, w="fill_container"), btn("Criar dossiê", variant="primary", icon_name="folder-plus", h=40, w="fill_container")]},
                ]),
                card(name="ConfirmDestructiveModal 440px", w=440, p=24, gap=14, extra={"effect": {"type": "shadow", "shadowType": "outer", "offset": {"x": 0, "y": 16}, "blur": 36, "color": "#0F172A22"}}, children=[
                    badge("Confirmação Obrigatória (Seção 7)", tone="crit"),
                    t("Arquivar este dossiê como improcedente?", size=16, weight="700", fill="$ink-primary"),
                    tw("Esta ação alterará o status de DOSSIE-2026-0042 para DESCARTADO e encerrará o monitoramento ativo dos contratos vinculados.", size=12, fill="$ink-secondary"),
                    field("Justificativa pericial obrigatória", "Justificativa técnica acatada pelo órgão de controle."),
                    {"type": "frame", "id": uid(), "name": "Acts", "width": "fill_container", "gap": 10, "children": [btn("Voltar", variant="outline", h=40, w="fill_container"), btn("Confirmar arquivamento", variant="danger", h=40, w="fill_container")]},
                ]),
            ],
        },
    )

def build_t05c_dossier_detail():
    body = {
        "type": "frame", "id": uid(), "name": "Workspace T05C", "width": 1200, "height": 840, "layout": "vertical", "padding": [20, 24], "gap": 16,
        "children": [
            card(name="DossierBanner", p=18, layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                    {"type": "frame", "id": uid(), "name": "R1", "gap": 10, "alignItems": "center", "children": [t("DOSSIE-2026-0042 • Op. Fronteira", size=16, weight="700", fill="$ink-primary"), badge("EM_INSTRUCAO", tone="brand"), badge("▲ Prioridade Crítica", tone="crit")]},
                    {"type": "frame", "id": uid(), "name": "TagsRow", "gap": 6, "alignItems": "center", "children": [
                        t("Tags (TagManager):", size=11, fill="$ink-muted"),
                        badge("#ConluioSocietário", tone="default"),
                        badge("#SobrepreçoAsfalto", tone="default"),
                        badge("+ Tag", tone="brand"),
                    ]},
                ]},
                {"type": "frame", "id": uid(), "name": "Acts", "gap": 10, "children": [btn("Compartilhar", variant="outline", icon_name="share-2", h=38), btn("Gerar PDF TCE", variant="primary", icon_name="file-text", h=38)]},
            ]),
            {"type": "frame", "id": uid(), "name": "ThreeZones", "width": "fill_container", "gap": 16, "children": [
                card(name="Zone1 Evidences", p=18, gap=10, children=[
                    t("1. Evidências & Timeline (UC-09)", size=14, weight="700", fill="$ink-primary"),
                    card([t("📄 Contrato CT-45/2024 — R$ 18,42M", size=12, weight="600", fill="$ink-primary"), t("Anexado há 2h por Dr. Marcelo", size=11, fill="$ink-muted")], p=10, fill="$bg-subtle", gap=2),
                    card([t("🏢 CONSTRUTORA ALPHA + BETA ENG.", size=12, weight="600", fill="$ink-primary"), t("Vínculo conjugal QSA comprovado", size=11, fill="$crit-ink")], p=10, fill="$bg-subtle", gap=2),
                    card([t("🕸️ Captura Subgrafo PNG (Conluio)", size=12, weight="600", fill="$ink-primary"), t("Salvo em 19/11/2026 • Rio Claro/SP", size=11, fill="$ink-muted")], p=10, fill="$bg-subtle", gap=2),
                ]),
                card(name="Zone2 Notes", p=18, gap=10, children=[
                    {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "children": [t("2. Caderno de notas do auditor", size=14, weight="700", fill="$ink-primary"), badge("✔ Salvo auto.", tone="success")]},
                    card(name="Editor", p=12, h=220, fill="$bg-subtle", gap=8, children=[
                        tw("Apontamento 01: Conforme extração do PNCP e QSA da Receita Federal, verifica-se direcionamento no Pregão 03/2024.", size=12, fill="$ink-primary"),
                        tw("Apontamento 02: Recomenda-se oficiar a Prefeitura de Rio Claro para suspensão cautelar de pagamentos (Art. 276 RITCU).", size=12, fill="$ink-secondary"),
                    ]),
                ]),
                card(name="Zone3 AI Synthesis", p=18, gap=10, children=[
                    t("3. Síntese forense acumulada (IA)", size=14, weight="700", fill="$ink-primary"),
                    card(name="AIBox", p=12, fill="$brand-tint", stroke="$brand-blue", gap=6, children=[
                        t("Matriz de Responsabilização Sugerida", size=12, weight="700", fill="$brand-ink"),
                        tw("• Art. 14, IV e Art. 156 Lei 14.133/2021\n• Débito potencial: R$ 4,22M (sobrepreço + aditivos)\n• Declaração de inidoneidade para ALPHA e BETA.", size=12, fill="$brand-ink"),
                    ]),
                    btn("Concluir para TCE / MPF", variant="dark", icon_name="check-circle", h=38, w="fill_container"),
                ]),
            ]},
        ],
    }
    return desktop_shell("T05C - Interior do dossiê evidências, tags, notas e PDF UC-09/10 (Desktop)", 3000, 3400, "investigacoes", "Dossiê DOSSIE-2026-0042", "Evidências e peça acusatória TCE", body)

def build_t05d_shared_investigation():
    return {
        "type": "frame", "id": uid(), "name": "T05D - Compartilhamento público SharedInvestigation (Desktop)", "x": 4500, "y": 3400,
        "width": 1440, "height": 900, "clip": True, "fill": "$bg-canvas", "cornerRadius": 14, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner", "layout": "vertical",
        "children": [
            {"type": "frame", "id": uid(), "name": "PublicTopBar", "width": 1440, "height": 64, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 48], "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "gap": 12, "alignItems": "center", "children": [
                    {"type": "frame", "id": uid(), "name": "Mark", "width": 30, "height": 30, "fill": "$brand-blue", "cornerRadius": 7, "justifyContent": "center", "alignItems": "center", "children": [t("BR", size=12, weight="700", fill="#FFFFFF")]},
                    t("BR-ACC • Relatório Público Compartilhado", size=15, weight="700", fill="$ink-primary"),
                    badge("Modo Somente Leitura (MPF / Procuradoria / Banca)", tone="brand"),
                ]},
                btn("Baixar cópia em PDF", variant="primary", icon_name="download", h=38),
            ]},
            {"type": "frame", "id": uid(), "name": "PublicBody", "width": 1440, "height": 836, "padding": [32, 160], "layout": "vertical", "gap": 18, "children": [
                card(name="SummaryCard", p=24, gap=8, children=[
                    {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [t("DOSSIE-2026-0042 — Operação Fronteira (Rio Claro/SP)", size=20, weight="700", fill="$ink-primary"), badge("✔ Encaminhado para TCE", tone="success")]},
                    t("Emitido em: 19/11/2026 • Auditor: Dr. Marcelo (TCU) • Volume Auditado: R$ 20.520.000,00", size=12, fill="$ink-secondary"),
                ]),
                card(name="EvidencesReadonly", p=20, gap=10, children=[
                    t("Entidades e achados materiais consolidados", size=15, weight="700", fill="$ink-primary"),
                    card([tw("1. CONSTRUTORA ALPHA LTDA (12.345.678/0001-90) — Contrato CT-45/2024 com estouro de aditivos (+29,7%) e salto de faturamento (+3.637%) no ano eleitoral.", size=13, fill="$ink-primary")], p=12, fill="$bg-subtle"),
                    card([tw("2. BETA ENGENHARIA LTDA (44.556.778/0001-01) — Participação em concorrência com sócio em vínculo conjugal direto de 1º grau.", size=13, fill="$ink-primary")], p=12, fill="$bg-subtle"),
                ]),
            ]},
        ],
    }

def build_t05e_alertas_watchlist():
    """T05E: Central de Alertas Contínuos & Watchlist de Empresas/Órgãos Monitorados"""
    body = {
        "type": "frame", "id": uid(), "name": "Workspace Watchlist", "width": 1200, "height": 840, "layout": "vertical", "padding": [24, 24], "gap": 16,
        "children": [
            {"type": "frame", "id": uid(), "name": "H", "width": "fill_container", "justifyContent": "space_between", "alignItems": "center", "children": [
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 2, "children": [
                    t("Central de alertas e monitoramento contínuo (Watchlist)", size=22, weight="700", fill="$ink-primary"),
                    t("Receba avisos automáticos sempre que uma empresa investigada vencer nova licitação ou sofrer sanção no CEIS.", size=13, fill="$ink-secondary"),
                ]},
                btn("+ Adicionar CNPJ ao radar", variant="primary", icon_name="bell-plus", h=38),
            ]},
            card(name="Alert1", p=16, fill="$crit-tint", stroke="$crit-ink", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                    {"type": "frame", "id": uid(), "name": "R", "gap": 8, "alignItems": "center", "children": [badge("▲ Novo • Há 18 min", tone="crit"), t("CONSTRUTORA ALPHA LTDA assinou novo aditivo de R$ 2,4M no PNCP", size=14, weight="700", fill="$crit-ink")]},
                    t("Alvo monitorado no DOSSIE-2026-0042 • Prefeitura Municipal de Rio Claro (SP)", size=12, fill="$crit-ink"),
                ]},
                btn("Inspecionar agora →", variant="danger", h=36),
            ]),
            card(name="Alert2", p=16, fill="$warn-tint", stroke="$warn-ink", layout="horizontal", extra={"justifyContent": "space_between", "alignItems": "center"}, children=[
                {"type": "frame", "id": uid(), "name": "L", "layout": "vertical", "gap": 4, "children": [
                    {"type": "frame", "id": uid(), "name": "R", "gap": 8, "alignItems": "center", "children": [badge("◆ Hoje 06:15", tone="warn"), t("Novo relatório da CGU cita sócio Carlos Eduardo Silva", size=14, weight="700", fill="$warn-ink")]},
                    t("Detectado pela carga automática do CGU Lakehouse • Município de Araras/SP", size=12, fill="$warn-ink"),
                ]},
                btn("Ler trecho do PDF →", variant="outline", h=36),
            ]),
        ],
    }
    return desktop_shell("T05E - Central de alertas e monitoramento contínuo Watchlist (Desktop)", 6000, 3400, "alertas", "Monitoramento", "Alertas em tempo real", body)

# ==============================================================================
# SEÇÃO 05 (y=4500): FISCALIZAÇÃO MOBILE EM CAMPO (6 TELAS 390x844)
# ==============================================================================

def mobile_frame(name, x, title, right_badge, badge_tone, body_children, active_tab="Riscos"):
    tabs = [("Riscos", "shield-alert"), ("Matriz", "table"), ("360º", "building-2"), ("Dossiês", "folder-lock")]
    tab_nodes = []
    for lbl, ico in tabs:
        on = lbl == active_tab
        tab_nodes.append({
            "type": "frame", "id": uid(), "name": f"MTab {lbl}", "layout": "vertical", "width": 72, "height": 48, "gap": 3, "alignItems": "center", "justifyContent": "center",
            "children": [ic(ico, size=18, fill="$brand-blue" if on else "$ink-muted"), t(lbl, size=11, weight="700" if on else "500", fill="$brand-blue" if on else "$ink-muted", line_height=1.1)],
        })

    return {
        "type": "frame", "id": uid(), "name": name, "x": x, "y": 4500, "width": 390, "height": 844, "clip": True,
        "fill": "$bg-canvas", "cornerRadius": 24, "stroke": "$border-base", "strokeWidth": 1, "strokeAlignment": "inner",
        "layout": "vertical", "justifyContent": "space_between",
        "children": [
            {"type": "frame", "id": uid(), "name": "TopWrap", "width": "fill_container", "layout": "vertical", "children": [
                {"type": "frame", "id": uid(), "name": "StatusBar", "width": "fill_container", "height": 34, "fill": "$bg-surface", "padding": [0, 18], "justifyContent": "space_between", "alignItems": "center",
                 "children": [t("09:41", font="JetBrains Mono", size=12, weight="600", fill="$ink-primary"), t("5G Campo • Sincronizado", size=11, weight="600", fill="$success-ink")]},
                {"type": "frame", "id": uid(), "name": "MobileHeader", "width": "fill_container", "height": 54, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"bottom": 1}, "strokeAlignment": "inner", "padding": [0, 16], "justifyContent": "space_between", "alignItems": "center",
                 "children": [t(title, size=16, weight="700", fill="$ink-primary"), badge(right_badge, tone=badge_tone)]},
                {"type": "frame", "id": uid(), "name": "MBody", "width": "fill_container", "layout": "vertical", "padding": 16, "gap": 12, "children": body_children},
            ]},
            {"type": "frame", "id": uid(), "name": "MobileBottomNav", "width": "fill_container", "height": 68, "fill": "$bg-surface", "stroke": "$border-base", "strokeWidth": {"top": 1}, "strokeAlignment": "inner", "padding": [4, 12], "justifyContent": "space_around", "alignItems": "center",
             "children": tab_nodes},
        ],
    }

def build_mobile_t00():
    return mobile_frame(
        "T00-Mobile - Login e Busca rápida CNPJ em campo (390x844)", 0, "BR-ACC Campo", "Dra. Carla", "brand",
        [
            card(name="MLogin", p=16, gap=10, children=[
                t("Acesso rápido à fiscalização in loco", size=15, weight="700", fill="$ink-primary"),
                field("Buscar CNPJ ou Razão Social", "12.345.678/0001-90", mono=True),
                btn("Consultar ficha da empresa (Touch 48px)", variant="primary", icon_name="search", h=48, w="fill_container"),
            ]),
            card(name="MRecent", p=14, gap=6, children=[
                t("Obra sob vistoria agendada hoje:", size=12, weight="700", fill="$ink-secondary"),
                tw("CONSTRUTORA ALPHA • Contrato CT-45/2024 (R$ 18,4M)", size=13, weight="600", fill="$ink-primary"),
            ]),
        ],
        active_tab="Riscos",
    )

def build_mobile_t01():
    return mobile_frame(
        "T01-Mobile - Central de riscos em campo (390x844)", 440, "Central de riscos", "▲ 173 alertas", "crit",
        [
            kpi_card("Volume sob risco", "R$ 840,2 M", "14 trilhas críticas", "▲ Ação in loco", "crit"),
            card(name="MC1", p=16, gap=8, children=[
                {"type": "frame", "id": uid(), "name": "R", "width": "fill_container", "justifyContent": "space_between", "children": [badge("TRILHA-01", tone="brand"), badge("▲ Crítico 98", tone="crit")]},
                t("Conluio societário em licitações", size=14, weight="700", fill="$ink-primary"),
                tw("38 contratos com sócios e cônjuges no mesmo lote.", size=12, fill="$ink-secondary"),
                btn("Explorar 38 contratos", variant="primary", h=48, w="fill_container"),
            ]),
        ],
        active_tab="Riscos",
    )

def build_mobile_t02():
    return mobile_frame(
        "T02-Mobile - Matriz e Bottom Sheet parecer IA (390x844)", 880, "Matriz • CT-45/2024", "▲ Risco 94", "crit",
        [
            card(name="ContractSel", p=14, fill="$brand-tint", stroke="$brand-blue", gap=4, children=[
                t("CT-45/2024 • Pref. Rio Claro (SP)", font="JetBrains Mono", size=12, weight="700", fill="$brand-ink"),
                t("CONSTRUTORA ALPHA LTDA • R$ 18,42M", size=13, weight="700", fill="$ink-primary"),
            ]),
            card(name="BottomSheet", p=16, gap=10, children=[
                badge("🤖 Parecer Gemini 3.5 Graph-RAG", tone="brand"),
                t("Indícios materiais detectados in loco:", size=14, weight="700", fill="$crit-ink"),
                tw("Sócio administrador compartilha endereço e vínculo conjugal com a licitante BETA ENGENHARIA (Súmula 222 TCU). Contrato sem equipe na RAIS.", size=12, fill="$ink-secondary"),
                btn("Ver ficha 360º da empresa", variant="primary", h=48, w="fill_container"),
                btn("Anexar ao dossiê de campo", variant="outline", h=48, w="fill_container"),
            ]),
        ],
        active_tab="Matriz",
    )

def build_mobile_t03():
    return mobile_frame(
        "T03-Mobile - Ficha 360º da empresa em campo (390x844)", 1320, "Dossiê 360º", "12.345.678/0001-90", "brand",
        [
            card(name="MHeaderComp", p=14, gap=6, children=[t("CONSTRUTORA ALPHA LTDA", size=15, weight="700", fill="$ink-primary"), badge("✔ ATIVA • Capital R$ 50k", tone="success")]),
            card(name="MSalto", p=14, fill="$crit-tint", stroke="$crit-ink", gap=4, children=[t("▲ Salto Quântico: +3.637% em 2022", size=13, weight="700", fill="$crit-ink"), t("2021: R$ 480k  ➔  2022: R$ 18,42M", font="JetBrains Mono", size=12, weight="600", fill="$crit-ink")]),
            card(name="MMap", p=14, fill="$warn-tint", stroke="$warn-ink", gap=4, children=[t("◆ Monopsônio Municipal (89,8%)", size=13, weight="700", fill="$warn-ink"), t("Rio Claro/SP: R$ 18,42M (7 contratos)", font="JetBrains Mono", size=12, fill="$warn-ink")]),
            btn("Verificar QSA & sócios (2 alertas)", variant="primary", h=48, w="fill_container"),
        ],
        active_tab="360º",
    )

def build_mobile_t04_qsa():
    return mobile_frame(
        "T04-Mobile - Sócios QSA e vínculos no celular (390x844)", 1760, "Sócios QSA", "2 alertas", "crit",
        [
            card(name="MQsa1", p=14, gap=6, children=[t("Carlos Eduardo Silva (60%)", size=14, weight="700", fill="$ink-primary"), t("CPF: ***.482.918-**", font="JetBrains Mono", size=12, fill="$ink-muted"), badge("▲ Sócio em +3 concorrentes", tone="crit")]),
            card(name="MQsa2", p=14, gap=6, children=[t("Mariana Santos Silva (40%)", size=14, weight="700", fill="$ink-primary"), t("CPF: ***.109.838-**", font="JetBrains Mono", size=12, fill="$ink-muted"), badge("▲ Cônjuge Servidor SIAPE", tone="crit")]),
            btn("Abrir grafo simplificado", variant="outline", icon_name="network", h=48, w="fill_container"),
        ],
        active_tab="360º",
    )

def build_mobile_t05():
    return mobile_frame(
        "T05-Mobile - Dossiê e notas de vistoria in loco (390x844)", 2200, "DOSSIE-2026-0042", "EM_INSTRUCAO", "brand",
        [
            card(name="MDossieInfo", p=14, gap=6, children=[t("Operação Fronteira — Rio Claro/SP", size=14, weight="700", fill="$ink-primary"), t("3 evidências juntadas • R$ 20,52M", font="JetBrains Mono", size=12, fill="$ink-secondary")]),
            card(name="MNotaCampo", p=14, gap=8, children=[
                t("Nota rápida de vistoria in loco:", size=13, weight="700", fill="$ink-primary"),
                card([tw("Foto do canteiro de obras sem placa ou maquinário compatível com os R$ 18,4M empenhados.", size=12, fill="$ink-secondary")], p=10, fill="$bg-subtle"),
                btn("Salvar nota no dossiê", variant="primary", h=48, w="fill_container"),
            ]),
        ],
        active_tab="Dossiês",
    )

def main():
    pen_data = {
        "version": "2.22",
        "fileToken": "b7a9c4e1-84ec-476c-bd6f-c36c96f942d3",
        "variables": {
            "bg-canvas": {"type": "color", "value": "#F8FAFC"},
            "bg-surface": {"type": "color", "value": "#FFFFFF"},
            "bg-subtle": {"type": "color", "value": "#F1F5F9"},
            "border-base": {"type": "color", "value": "#E2E8F0"},
            "border-light": {"type": "color", "value": "#F1F5F9"},
            "ink-primary": {"type": "color", "value": "#0F172A"},
            "ink-secondary": {"type": "color", "value": "#475569"},
            "ink-muted": {"type": "color", "value": "#64748B"},
            "brand-blue": {"type": "color", "value": "#0284C7"},
            "brand-tint": {"type": "color", "value": "#F0F9FF"},
            "brand-ink": {"type": "color", "value": "#075985"},
            "warn-tint": {"type": "color", "value": "#FFF7ED"},
            "warn-ink": {"type": "color", "value": "#C2410C"},
            "med-tint": {"type": "color", "value": "#FEF3C7"},
            "med-ink": {"type": "color", "value": "#92400E"},
            "crit-tint": {"type": "color", "value": "#FEF2F2"},
            "crit-ink": {"type": "color", "value": "#991B1B"},
            "success-tint": {"type": "color", "value": "#ECFDF5"},
            "success-ink": {"type": "color", "value": "#065F46"},
        },
        "children": [
            # Seção 01 (8 telas)
            section_banner(0, 0, "01", "Acesso, cadastro, início, busca unificada, modais e estados", "Login (T00A), Cadastro (T00B), Dashboard (T00C), Busca (T00D), Omnibox/Atalhos (T00E), Perfil (T00F), Sincronizar Base (T00G), Modais & Estados (T00H)", 11940),
            build_t00a_login(),
            build_t00b_cadastro(),
            build_t00c_dashboard(),
            build_t00d_busca(),
            build_t00e_omnibox_atalhos(),
            build_t00f_perfil_preferencias(),
            build_t00g_modal_sincronizar_base(),
            build_t00h_modais_e_estados(),

            # Seção 02 (7 telas)
            section_banner(0, 1100, "02", "Core de auditoria: 86 tipologias, matrizes, abas da gaveta e modais de risco", "Central 86 trilhas (T01A), Detalhe trilha (T01B), Contratos+Parecer IA (T02A), Gaveta Abas 1/2 (T02B), CEIS (T02C), Score/Evidências (T02D), Exportar CSV (T02E)", 10440),
            build_t01a_riscos(),
            build_t01b_tipologia_detalhe(),
            build_t02a_contratos_drawer_ia(),
            build_t02b_gaveta_abas_1_e_2(),
            build_t02c_fornecedores_ceis(),
            build_t02d_modais_risco_evidencias(),
            build_t02e_export_csv(),

            # Seção 03 (9 telas)
            section_banner(0, 2200, "03", "Dossiê 360º ('ERP Forense'), CGU Lakehouse 10k PDFs, grafo 2D e padrões", "Evolução (T03A), Mapa (T03B), QSA (T03C), Contratos (T03D), Timeline (T03E), CGU PDFs (T03F), Grafo 2D (T04A), Contexto/Offline (T04B), Padrões/Baseline (T04C)", 13440),
            build_t03a_temporal(),
            build_t03b_mapa_monopsonio(),
            build_t03c_qsa_societario(),
            build_t03d_contratos_aditivos(),
            build_t03e_timeline_corporativa(),
            build_t03f_cgu_lakehouse(),
            build_t04a_grafo(),
            build_t04b_grafo_contexto_fallback(),
            build_t04c_padroes_baseline(),

            # Seção 04 (5 telas)
            section_banner(0, 3300, "04", "Central de investigações, modais de criação/confirmação, alertas e link público", "Kanban (T05A), Novo Dossiê/Confirmação (T05B), Evidências/Tags/PDF (T05C), Compartilhamento MPF (T05D), Alertas Watchlist (T05E)", 7440),
            build_t05a_kanban(),
            build_t05b_modais_novo_dossie_confirmacao(),
            build_t05c_dossier_detail(),
            build_t05d_shared_investigation(),
            build_t05e_alertas_watchlist(),

            # Seção 05 (6 telas Mobile)
            section_banner(0, 4400, "05", "Fiscalização em campo — App Mobile Completo (390×844 • Dra. Carla)", "Login/Busca (T00), Riscos (T01), Matriz/Sheet IA (T02), Ficha 360º (T03), QSA (T04), Vistoria Notas (T05)", 2590),
            build_mobile_t00(),
            build_mobile_t01(),
            build_mobile_t02(),
            build_mobile_t03(),
            build_mobile_t04_qsa(),
            build_mobile_t05(),
        ],
    }

    with open("design/bracc-sovereign-audit.pen", "w", encoding="utf-8") as f:
        json.dump(pen_data, f, indent=2, ensure_ascii=False)

    screens = [c for c in pen_data["children"] if not c["name"].startswith("Section")]
    sections = [c for c in pen_data["children"] if c["name"].startswith("Section")]
    print(f"Sucesso! Gerado design/bracc-sovereign-audit.pen com {len(sections)} seções e {len(screens)} telas completas.")

if __name__ == "__main__":
    main()
