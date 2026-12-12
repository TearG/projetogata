"""
Análise Macroeconômica do Salário Mínimo no Brasil — Dashboard Executivo Interativo
===================================================================================
Gera um relatório web interativo de padrão executivo (HTML autocontido + Plotly.js)
com KPIs consolidados, análise de poder de compra real (IPCA), ciclos interanuais (YoY),
comprometimento pela cesta básica (DIEESE), decomposição orçamentária (POF/IBGE) e
projeção econométrica de 12 meses (Holt-Winters).

Autora: Vanessa de Carvalho Faria | Portfólio de Análise & Ciência de Dados
"""

import json
import os
import pandas as pd
import numpy as np
import plotly.graph_objects as go


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Paleta Corporativa Executiva (Financial Times / Banco Central / Consultoria BI)
PALETTE = {
    "navy": "#0F172A",
    "slate": "#334155",
    "muted": "#64748B",
    "blue": "#1D4ED8",
    "blue_soft": "rgba(29, 78, 216, 0.10)",
    "emerald": "#059669",
    "emerald_soft": "rgba(5, 150, 105, 0.14)",
    "amber": "#D97706",
    "amber_soft": "rgba(217, 119, 6, 0.14)",
    "red": "#DC2626",
    "red_soft": "rgba(220, 38, 38, 0.10)",
    "indigo": "#4F46E5",
    "grid": "#E2E8F0",
    "axis": "#CBD5E1",
}

MESES_PT = {
    1: "Jan", 2: "Fev", 3: "Mar", 4: "Abr", 5: "Mai", 6: "Jun",
    7: "Jul", 8: "Ago", 9: "Set", 10: "Out", 11: "Nov", 12: "Dez",
}


def fmt_brl(val: float, decimals: int = 2) -> str:
    """Formata número em padrão monetário brasileiro (R$ 1.621,00)."""
    formatted = f"{val:,.{decimals}f}"
    return "R$ " + formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(val: float, decimals: int = 1, signed: bool = False) -> str:
    """Formata percentual em padrão brasileiro (+148,8%)."""
    sign = "+" if (signed and val > 0) else ""
    return f"{sign}{val:.{decimals}f}%".replace(".", ",")


def fmt_mes_ano(ts: pd.Timestamp) -> str:
    return f"{MESES_PT[ts.month]}/{ts.year}"


def base_layout(fig: go.Figure, y_title: str = "", height: int = 410, show_legend: bool = True) -> go.Figure:
    """Aplica estilo editorial limpo, tipografia moderna e tooltips executivos."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif", size=12, color=PALETTE["slate"]),
        margin=dict(t=24, b=44, l=56, r=24),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#334155",
            font=dict(color="#F8FAFC", size=12, family="Inter, sans-serif"),
        ),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=12),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=PALETTE["axis"],
        linewidth=1,
        tickfont=dict(size=11),
        zeroline=False,
    )
    fig.update_yaxes(
        title=dict(text=y_title, font=dict(size=11, color=PALETTE["muted"])),
        showgrid=True,
        gridcolor=PALETTE["grid"],
        gridwidth=1,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(size=11),
        zeroline=False,
    )
    return fig


def calcular_metricas_modelo(df_real: pd.DataFrame) -> dict:
    """Calcula métricas reais de ajuste in-sample do Holt-Winters, com fallback seguro."""
    metrics = {"n_obs": len(df_real), "mae": None, "rmse": None, "mape": None}
    try:
        from statsmodels.tsa.holtwinters import ExponentialSmoothing
        serie = df_real.set_index("data")["salario_real"].asfreq("MS").ffill()
        modelo = ExponentialSmoothing(
            serie,
            trend="add",
            seasonal="add",
            seasonal_periods=12,
            initialization_method="estimated",
        ).fit(optimized=True)
        fitted = modelo.fittedvalues
        err = serie - fitted
        metrics["mae"] = float(np.mean(np.abs(err)))
        metrics["rmse"] = float(np.sqrt(np.mean(err ** 2)))
        metrics["mape"] = float(np.mean(np.abs(err / serie)) * 100)
    except Exception:
        pass
    return metrics


def criar_dashboard():
    print("Gerando Dashboard Executivo — Salário Mínimo no Brasil...")

    # 1. Carregamento e higiene dos datasets
    df_gastos = pd.read_csv(os.path.join(DATA_DIR, "distribuicao_gastos.csv"))
    df_real = pd.read_csv(os.path.join(DATA_DIR, "salario_real_historico.csv"), parse_dates=["data"]).sort_values("data")
    df_prev = pd.read_csv(os.path.join(DATA_DIR, "previsao_poder_compra.csv"), parse_dates=["data"]).sort_values("data")
    df_cesta = (
        pd.read_csv(os.path.join(DATA_DIR, "cesta_basica_enriquecida.csv"), parse_dates=["data"])
        .dropna(subset=["cesta_basica", "perc_salario"])
        .sort_values("data")
    )

    df_m = df_real[df_real["data"] >= "2000-01-01"].copy()
    df_c = df_cesta[df_cesta["data"] >= "2015-01-01"].copy()
    df_c["sobra_liquida"] = (df_c["salario_minimo"] - df_c["cesta_basica"]).round(2)

    df_hist_prev = df_prev[df_prev["tipo"] == "histórico"].copy()
    df_futuro = df_prev[df_prev["tipo"] == "previsão"].copy()

    # 2. KPIs e estatísticas consolidadas
    primeiro = df_m.iloc[0]
    ultimo = df_m.iloc[-1]
    data_inicio = fmt_mes_ano(primeiro["data"])
    data_fim = fmt_mes_ano(ultimo["data"])

    sm_inicio = float(primeiro["salario_minimo"])
    sm_atual = float(ultimo["salario_minimo"])
    real_inicio = float(primeiro["salario_real"])
    real_atual = float(ultimo["salario_real"])
    indice_base_atual = float(ultimo["indice_base"])

    ganho_nominal_pct = (sm_atual / sm_inicio - 1) * 100
    ganho_real_pct = (real_atual / real_inicio - 1) * 100
    ipca_acum_pct = (indice_base_atual - 1) * 100
    corrosao_pct = (1 - real_atual / sm_atual) * 100
    var_yoy_atual = float(ultimo["var_anual_real"])

    idx_pico_real = df_m["salario_real"].idxmax()
    pico_real_val = float(df_m.loc[idx_pico_real, "salario_real"])
    pico_real_dt = fmt_mes_ano(df_m.loc[idx_pico_real, "data"])

    # Cesta básica
    ultima_cesta = df_c.iloc[-1]
    cesta_atual = float(ultima_cesta["cesta_basica"])
    perc_cesta_atual = float(ultima_cesta["perc_salario"])
    sobra_atual = float(ultima_cesta["sobra_liquida"])
    data_cesta_fim = fmt_mes_ano(ultima_cesta["data"])

    idx_pico_cesta = df_c["perc_salario"].idxmax()
    pico_cesta_pct = float(df_c.loc[idx_pico_cesta, "perc_salario"])
    pico_cesta_val = float(df_c.loc[idx_pico_cesta, "cesta_basica"])
    pico_cesta_dt = fmt_mes_ano(df_c.loc[idx_pico_cesta, "data"])
    meses_acima_50 = int((df_c["perc_salario"] >= 50.0).sum())
    pct_meses_acima_50 = (meses_acima_50 / len(df_c)) * 100

    # POF / Orçamento
    df_gastos = df_gastos.sort_values("Percentual", ascending=False).reset_index(drop=True)
    # Recalcular Valor_R$ sobre o SM atual para garantir 100% de consistência
    df_gastos["Valor_R$"] = (df_gastos["Percentual"] / 100.0 * sm_atual).round(2)
    top3_pct = float(df_gastos.head(3)["Percentual"].sum())
    top3_val = float(df_gastos.head(3)["Valor_R$"].sum())
    lazer_row = df_gastos[df_gastos["Categoria"].str.contains("Lazer", case=False)]
    lazer_val = float(lazer_row["Valor_R$"].iloc[0]) if not lazer_row.empty else 0.0
    lazer_pct = float(lazer_row["Percentual"].iloc[0]) if not lazer_row.empty else 0.0

    # Previsão Holt-Winters
    prev_fim = df_futuro.iloc[-1]
    prev_inicio_dt = fmt_mes_ano(df_futuro.iloc[0]["data"])
    prev_fim_dt = fmt_mes_ano(prev_fim["data"])
    prev_fim_val = float(prev_fim["valor"])
    prev_fim_inf = float(prev_fim["limite_inferior"])
    prev_fim_sup = float(prev_fim["limite_superior"])
    prev_delta_pct = (prev_fim_val / real_atual - 1) * 100
    hw_metrics = calcular_metricas_modelo(df_m)

    # =========================================================================
    # GRÁFICO 1 — SALÁRIO NOMINAL VS. PODER DE COMPRA REAL (COM ÁREA DE EROSÃO)
    # =========================================================================
    fig_nominal_real = go.Figure()
    fig_nominal_real.add_trace(go.Scatter(
        x=df_m["data"],
        y=df_m["salario_real"],
        name="Poder de Compra Real (R$ de Jan/2000)",
        line=dict(color=PALETTE["emerald"], width=2.8),
        hovertemplate="Real (base 2000): <b>R$ %{y:,.2f}</b><extra></extra>",
    ))
    fig_nominal_real.add_trace(go.Scatter(
        x=df_m["data"],
        y=df_m["salario_minimo"],
        name="Salário Mínimo Nominal (R$ correntes)",
        line=dict(color=PALETTE["blue"], width=2.8),
        fill="tonexty",
        fillcolor="rgba(29, 78, 216, 0.08)",
        hovertemplate="Nominal: <b>R$ %{y:,.2f}</b><extra></extra>",
    ))
    fig_nominal_real.add_annotation(
        x=ultimo["data"],
        y=sm_atual,
        text=f"Nominal: {fmt_brl(sm_atual, 0)}",
        showarrow=True,
        arrowhead=2,
        arrowsize=0.8,
        arrowcolor=PALETTE["blue"],
        ax=-58,
        ay=-26,
        font=dict(size=11, color=PALETTE["blue"], family="Inter, sans-serif"),
        bgcolor="rgba(255,255,255,0.88)",
        bordercolor=PALETTE["blue"],
        borderwidth=1,
        borderpad=4,
    )
    fig_nominal_real.add_annotation(
        x=ultimo["data"],
        y=real_atual,
        text=f"Real (2000): {fmt_brl(real_atual)}",
        showarrow=True,
        arrowhead=2,
        arrowsize=0.8,
        arrowcolor=PALETTE["emerald"],
        ax=-68,
        ay=30,
        font=dict(size=11, color=PALETTE["emerald"], family="Inter, sans-serif"),
        bgcolor="rgba(255,255,255,0.88)",
        bordercolor=PALETTE["emerald"],
        borderwidth=1,
        borderpad=4,
    )
    fig_nominal_real.add_annotation(
        x="2020-06-01",
        y=680,
        text="Área sombreada = erosão inflacionária (IPCA)",
        showarrow=False,
        font=dict(size=11, color=PALETTE["muted"]),
    )
    base_layout(fig_nominal_real, y_title="Valor Mensal (R$)", height=420)
    fig_nominal_real.update_xaxes(
        rangeselector=dict(
            buttons=[
                dict(count=5, label="5A", step="year", stepmode="backward"),
                dict(count=10, label="10A", step="year", stepmode="backward"),
                dict(count=15, label="15A", step="year", stepmode="backward"),
                dict(step="all", label="Série Completa (2000+)"),
            ],
            bgcolor="#F1F5F9",
            activecolor="#1D4ED8",
            font=dict(size=11),
            x=1,
            xanchor="right",
            y=1.12,
        ),
        rangeslider=dict(visible=False),
    )
    fig_nominal_real.update_yaxes(tickprefix="R$ ", separatethousands=True)

    # =========================================================================
    # GRÁFICO 2 — CICLOS DE GANHO E PERDA REAL INTERANUAL (YoY %)
    # =========================================================================
    df_yoy = df_m.dropna(subset=["var_anual_real"]).copy()
    bar_colors = [PALETTE["emerald"] if v >= 0 else PALETTE["red"] for v in df_yoy["var_anual_real"]]

    fig_yoy = go.Figure()
    fig_yoy.add_trace(go.Bar(
        x=df_yoy["data"],
        y=df_yoy["var_anual_real"],
        marker_color=bar_colors,
        name="Variação Real (YoY %)",
        hovertemplate="Variação Real 12M: <b>%{y:+.2f}%</b><extra></extra>",
    ))
    fig_yoy.add_hline(y=0, line_width=1.2, line_color=PALETTE["slate"])
    # Média histórica YoY
    media_yoy = float(df_yoy["var_anual_real"].mean())
    fig_yoy.add_hline(
        y=media_yoy,
        line_dash="dot",
        line_width=1.4,
        line_color=PALETTE["blue"],
        annotation_text=f"Média histórica: {fmt_pct(media_yoy, 1, signed=True)}/ano",
        annotation_position="top right",
        annotation_font=dict(size=11, color=PALETTE["blue"]),
    )
    base_layout(fig_yoy, y_title="Variação Real 12M (%)", height=360, show_legend=False)
    fig_yoy.update_yaxes(ticksuffix="%")

    # =========================================================================
    # GRÁFICO 3 — COMPROMETIMENTO PELA CESTA BÁSICA (DIEESE)
    # =========================================================================
    fig_cesta = go.Figure()
    # Zona crítica >= 50%
    fig_cesta.add_hrect(
        y0=50,
        y1=max(62, pico_cesta_pct + 3),
        fillcolor="rgba(220, 38, 38, 0.06)",
        line_width=0,
        annotation_text="Zona crítica (≥ 50% do SM)",
        annotation_position="top left",
        annotation_font=dict(size=10, color=PALETTE["red"]),
    )
    fig_cesta.add_trace(go.Scatter(
        x=df_c["data"],
        y=df_c["perc_salario"],
        name="% do Salário Mínimo",
        line=dict(color=PALETTE["amber"], width=2.6),
        fill="tozeroy",
        fillcolor="rgba(217, 119, 6, 0.12)",
        customdata=np.stack([df_c["cesta_basica"], df_c["salario_minimo"], df_c["sobra_liquida"]], axis=-1),
        hovertemplate=(
            "Comprometimento: <b>%{y:.1f}%</b><br>"
            "Cesta Básica: R$ %{customdata[0]:,.2f}<br>"
            "Salário Mínimo: R$ %{customdata[1]:,.2f}<br>"
            "Sobra Líquida: R$ %{customdata[2]:,.2f}<extra></extra>"
        ),
    ))
    fig_cesta.add_hline(y=50, line_dash="dash", line_width=1.5, line_color=PALETTE["red"])
    fig_cesta.add_annotation(
        x=df_c.loc[idx_pico_cesta, "data"],
        y=pico_cesta_pct,
        text=f"Pico {pico_cesta_dt}: {fmt_pct(pico_cesta_pct)}",
        showarrow=True,
        arrowhead=2,
        arrowcolor=PALETTE["red"],
        ax=0,
        ay=-26,
        font=dict(size=10.5, color=PALETTE["red"]),
        bgcolor="rgba(255,255,255,0.9)",
        bordercolor=PALETTE["red"],
        borderwidth=1,
        borderpad=3,
    )
    base_layout(fig_cesta, y_title="% do Salário Mínimo", height=360, show_legend=False)
    fig_cesta.update_yaxes(ticksuffix="%", range=[35, max(62, pico_cesta_pct + 4)])

    # =========================================================================
    # GRÁFICO 4 — ORÇAMENTO FAMILIAR (POF/IBGE) — BARRAS HORIZONTAIS ORDENADAS
    # =========================================================================
    df_g_plot = df_gastos.iloc[::-1].copy()
    bar_palette = [
        "#94A3B8", "#94A3B8", "#64748B", "#64748B",
        "#475569", "#3B82F6", "#2563EB", "#1D4ED8", "#0F172A"
    ]
    if len(df_g_plot) != len(bar_palette):
        bar_palette = [PALETTE["blue"]] * len(df_g_plot)

    fig_pof = go.Figure(go.Bar(
        y=df_g_plot["Categoria"],
        x=df_g_plot["Percentual"],
        orientation="h",
        marker=dict(color=bar_palette, cornerradius=4),
        text=[f"{fmt_pct(p)}  ({fmt_brl(v)})" for p, v in zip(df_g_plot["Percentual"], df_g_plot["Valor_R$"])],
        textposition="outside",
        textfont=dict(size=11.5),
        customdata=df_g_plot["Valor_R$"],
        hovertemplate="<b>%{y}</b><br>Participação: %{x:.1f}%<br>Valor mensal: R$ %{customdata:,.2f}<extra></extra>",
    ))
    base_layout(fig_pof, y_title="", height=370, show_legend=False)
    fig_pof.update_layout(hovermode="closest", margin=dict(t=16, b=36, l=185, r=115))
    fig_pof.update_xaxes(
        showgrid=True,
        gridcolor=PALETTE["grid"],
        ticksuffix="%",
        range=[0, df_g_plot["Percentual"].max() * 1.38],
        title=dict(text="Participação no Orçamento Familiar (%)", font=dict(size=11, color=PALETTE["muted"])),
    )
    fig_pof.update_yaxes(showgrid=False)

    # =========================================================================
    # GRÁFICO 5 — PROJEÇÃO ECONOMÉTRICA HOLT-WINTERS (HISTÓRICO RECENTE + 12M)
    # =========================================================================
    # Conectar último ponto histórico ao primeiro ponto da previsão para linha contínua
    ponto_conexao = df_hist_prev.iloc[[-1]].copy()
    ponto_conexao["limite_superior"] = ponto_conexao["valor"]
    ponto_conexao["limite_inferior"] = ponto_conexao["valor"]
    df_futuro_conn = pd.concat([ponto_conexao, df_futuro], ignore_index=True)

    fig_prev = go.Figure()
    fig_prev.add_trace(go.Scatter(
        x=df_hist_prev["data"],
        y=df_hist_prev["valor"],
        name="Salário Real Observado (Base 2000)",
        line=dict(color=PALETTE["blue"], width=2.5),
        hovertemplate="Observado: <b>R$ %{y:,.2f}</b><extra></extra>",
    ))
    fig_prev.add_trace(go.Scatter(
        x=pd.concat([df_futuro_conn["data"], df_futuro_conn["data"].iloc[::-1]]),
        y=pd.concat([df_futuro_conn["limite_superior"], df_futuro_conn["limite_inferior"].iloc[::-1]]),
        fill="toself",
        fillcolor="rgba(217, 119, 6, 0.16)",
        line=dict(color="rgba(255,255,255,0)"),
        name="Intervalo de Incerteza (±5%)",
        hoverinfo="skip",
    ))
    fig_prev.add_trace(go.Scatter(
        x=df_futuro_conn["data"],
        y=df_futuro_conn["valor"],
        name="Projeção Holt-Winters (12 meses)",
        line=dict(color=PALETTE["amber"], width=3, dash="dot"),
        mode="lines+markers",
        marker=dict(size=5, color=PALETTE["amber"]),
        customdata=np.stack([df_futuro_conn["limite_inferior"], df_futuro_conn["limite_superior"]], axis=-1),
        hovertemplate=(
            "Projeção Central: <b>R$ %{y:,.2f}</b><br>"
            "Faixa (±5%): R$ %{customdata[0]:,.2f} – R$ %{customdata[1]:,.2f}<extra></extra>"
        ),
    ))
    data_corte = df_hist_prev["data"].iloc[-1]
    fig_prev.add_vline(
        x=data_corte,
        line_dash="dash",
        line_width=1.3,
        line_color=PALETTE["muted"],
    )
    fig_prev.add_annotation(
        x=data_corte,
        y=1.0,
        yref="paper",
        text=f"Início da projeção ({data_fim})",
        showarrow=False,
        xanchor="right",
        yanchor="top",
        xshift=-6,
        font=dict(size=10.5, color=PALETTE["muted"]),
    )
    base_layout(fig_prev, y_title="Poder de Compra Real (R$ de Jan/2000)", height=400)
    fig_prev.update_xaxes(
        range=["2018-01-01", df_futuro["data"].max() + pd.DateOffset(months=2)],
        rangeselector=dict(
            buttons=[
                dict(count=5, label="Últimos 5A + Prev.", step="year", stepmode="backward"),
                dict(count=10, label="Últimos 10A + Prev.", step="year", stepmode="backward"),
                dict(step="all", label="Série Completa (2000–2027)"),
            ],
            bgcolor="#F1F5F9",
            activecolor="#1D4ED8",
            font=dict(size=11),
            x=1,
            xanchor="right",
            y=1.12,
        ),
    )
    fig_prev.update_yaxes(tickprefix="R$ ")

    # =========================================================================
    # TABELAS ESTRUTURADAS (ORÇAMENTO POF + PREVISÃO MENSAL)
    # =========================================================================
    pof_rows_html = []
    for idx, row in enumerate(df_gastos.itertuples(index=False)):
        badge_cls = "tag-core" if idx < 3 else ("tag-mid" if idx < 5 else "tag-low")
        grupo = "Essencial" if idx < 3 else ("Prioritário" if idx < 5 else "Demais")
        cat_label = str(row[0]).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        pof_rows_html.append(
            f"""
            <tr>
                <td><span class="cat-name">{cat_label}</span></td>
                <td><span class="tag {badge_cls}">{grupo}</span></td>
                <td class="num">{fmt_pct(row[1])}</td>
                <td class="num strong">{fmt_brl(row[2])}</td>
            </tr>
            """
        )

    prev_rows_html = []
    # Exibir marcos trimestrais (meses 3, 6, 9, 12) + 1º mês para tabela limpa
    indices_tabela = sorted(set([0, 2, 5, 8, len(df_futuro) - 1]))
    for i in indices_tabela:
        if i < len(df_futuro):
            r = df_futuro.iloc[i]
            delta = (r["valor"] / real_atual - 1) * 100
            prev_rows_html.append(
                f"""
                <tr>
                    <td class="strong">{fmt_mes_ano(r['data'])}</td>
                    <td class="num strong">{fmt_brl(r['valor'])}</td>
                    <td class="num">{fmt_brl(r['limite_inferior'])} – {fmt_brl(r['limite_superior'])}</td>
                    <td class="num {'pos' if delta >= 0 else 'neg'}">{fmt_pct(delta, 2, signed=True)}</td>
                </tr>
                """
            )

    # Métricas do modelo formatadas
    mae_txt = fmt_brl(hw_metrics["mae"]) if hw_metrics["mae"] is not None else "N/D"
    rmse_txt = fmt_brl(hw_metrics["rmse"]) if hw_metrics["rmse"] is not None else "N/D"
    mape_txt = fmt_pct(hw_metrics["mape"], 2) if hw_metrics["mape"] is not None else "N/D"

    # Serializar figuras para JS (permite alternar tema Claro/Escuro em tempo real!)
    charts_payload = {
        "chart-nominal-real": json.loads(fig_nominal_real.to_json()),
        "chart-yoy": json.loads(fig_yoy.to_json()),
        "chart-cesta": json.loads(fig_cesta.to_json()),
        "chart-pof": json.loads(fig_pof.to_json()),
        "chart-previsao": json.loads(fig_prev.to_json()),
    }
    charts_json = json.dumps(charts_payload, ensure_ascii=False)

    # =========================================================================
    # TEMPLATE HTML EXECUTIVO AUTOCONTIDO
    # =========================================================================
    html_template = f"""<!DOCTYPE html>
<html lang="pt-BR" data-theme="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Análise Macroeconômica do Salário Mínimo no Brasil | Vanessa Faria</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:wght@600;700&display=swap" rel="stylesheet">
    <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
    <style>
        :root {{
            --bg: #F8FAFC;
            --surface: #FFFFFF;
            --surface-alt: #F1F5F9;
            --border: #E2E8F0;
            --text: #0F172A;
            --text-secondary: #334155;
            --muted: #64748B;
            --accent: #1D4ED8;
            --accent-bg: rgba(29, 78, 216, 0.08);
            --emerald: #059669;
            --emerald-bg: rgba(5, 150, 105, 0.10);
            --amber: #B45309;
            --amber-bg: rgba(217, 119, 6, 0.12);
            --red: #DC2626;
            --red-bg: rgba(220, 38, 38, 0.10);
            --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
        }}

        [data-theme="dark"] {{
            --bg: #0B1120;
            --surface: #111827;
            --surface-alt: #1E293B;
            --border: #1F2937;
            --text: #F8FAFC;
            --text-secondary: #CBD5E1;
            --muted: #94A3B8;
            --accent: #60A5FA;
            --accent-bg: rgba(96, 165, 250, 0.14);
            --emerald: #34D399;
            --emerald-bg: rgba(52, 211, 153, 0.14);
            --amber: #FBBF24;
            --amber-bg: rgba(251, 191, 36, 0.14);
            --red: #F87171;
            --red-bg: rgba(248, 113, 113, 0.14);
            --shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
        }}

        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        html {{ scroll-behavior: smooth; }}

        body {{
            background-color: var(--bg);
            color: var(--text);
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            line-height: 1.55;
            -webkit-font-smoothing: antialiased;
        }}

        /* Top Navigation Bar */
        .topbar {{
            position: sticky;
            top: 0;
            z-index: 50;
            background: var(--surface);
            border-bottom: 1px solid var(--border);
            backdrop-filter: blur(8px);
        }}
        .topbar-inner {{
            max-width: 1280px;
            margin: 0 auto;
            padding: 12px 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            flex-wrap: wrap;
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 700;
            font-size: 0.92rem;
            letter-spacing: -0.01em;
            color: var(--text);
        }}
        .brand-mark {{
            width: 10px;
            height: 24px;
            border-radius: 3px;
            background: linear-gradient(180deg, #1D4ED8 0%, #059669 100%);
        }}
        .nav-links {{
            display: flex;
            gap: 18px;
            flex-wrap: wrap;
        }}
        .nav-links a {{
            text-decoration: none;
            color: var(--muted);
            font-size: 0.84rem;
            font-weight: 500;
            transition: color 0.15s ease;
        }}
        .nav-links a:hover {{ color: var(--accent); }}

        .actions {{
            display: flex;
            gap: 8px;
        }}
        .btn {{
            border: 1px solid var(--border);
            background: var(--surface-alt);
            color: var(--text);
            padding: 7px 12px;
            border-radius: 7px;
            font-size: 0.8rem;
            font-weight: 600;
            cursor: pointer;
            font-family: inherit;
            transition: all 0.15s ease;
        }}
        .btn:hover {{ border-color: var(--accent); color: var(--accent); }}
        .btn-primary {{
            background: #1D4ED8;
            border-color: #1D4ED8;
            color: #FFFFFF;
        }}
        .btn-primary:hover {{ background: #1E40AF; color: #FFFFFF; }}

        /* Main Container */
        .container {{
            max-width: 1280px;
            margin: 0 auto;
            padding: 32px 24px 64px;
        }}

        /* Executive Header */
        .hero {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-top: 4px solid #1D4ED8;
            border-radius: 12px;
            padding: 28px 32px;
            box-shadow: var(--shadow);
            margin-bottom: 24px;
        }}
        .eyebrow {{
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: var(--accent);
            background: var(--accent-bg);
            padding: 4px 10px;
            border-radius: 999px;
            margin-bottom: 12px;
        }}
        .hero h1 {{
            font-family: 'Source Serif 4', Georgia, serif;
            font-size: clamp(1.65rem, 2.8vw, 2.35rem);
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--text);
            line-height: 1.2;
            margin-bottom: 10px;
        }}
        .hero-subtitle {{
            color: var(--text-secondary);
            font-size: 0.98rem;
            max-width: 880px;
            margin-bottom: 18px;
        }}
        .meta-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px 24px;
            padding-top: 14px;
            border-top: 1px solid var(--border);
            font-size: 0.8rem;
            color: var(--muted);
        }}
        .meta-bar strong {{ color: var(--text-secondary); font-weight: 600; }}

        /* KPI Strip */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .kpi-card {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 18px 20px;
            box-shadow: var(--shadow);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 8px;
        }}
        .kpi-label {{
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted);
        }}
        .kpi-value {{
            font-size: 1.65rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--text);
            line-height: 1.15;
        }}
        .kpi-footer {{
            display: flex;
            flex-direction: column;
            gap: 4px;
        }}
        .pill {{
            display: inline-flex;
            align-items: center;
            width: fit-content;
            font-size: 0.74rem;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 6px;
        }}
        .pill-blue {{ background: var(--accent-bg); color: var(--accent); }}
        .pill-green {{ background: var(--emerald-bg); color: var(--emerald); }}
        .pill-amber {{ background: var(--amber-bg); color: var(--amber); }}
        .pill-red {{ background: var(--red-bg); color: var(--red); }}
        .kpi-sub {{
            font-size: 0.76rem;
            color: var(--muted);
        }}

        /* Executive Findings */
        .findings-grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }}
        .finding-card {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-left: 3px solid var(--accent);
            border-radius: 10px;
            padding: 16px 18px;
            box-shadow: var(--shadow);
        }}
        .finding-card.warn {{ border-left-color: #D97706; }}
        .finding-card.ok {{ border-left-color: #059669; }}
        .finding-title {{
            font-size: 0.82rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text);
            margin-bottom: 6px;
        }}
        .finding-text {{
            font-size: 0.87rem;
            color: var(--text-secondary);
        }}

        /* Chart Panels */
        .panel {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 24px 26px;
            box-shadow: var(--shadow);
            margin-bottom: 24px;
            scroll-margin-top: 72px;
        }}
        .panel-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 16px;
            margin-bottom: 14px;
            flex-wrap: wrap;
        }}
        .panel-kicker {{
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--accent);
            margin-bottom: 4px;
        }}
        .panel h2 {{
            font-size: 1.18rem;
            font-weight: 700;
            color: var(--text);
            letter-spacing: -0.01em;
            margin-bottom: 4px;
        }}
        .panel-desc {{
            font-size: 0.88rem;
            color: var(--text-secondary);
            max-width: 820px;
        }}
        .panel-source {{
            font-size: 0.75rem;
            color: var(--muted);
            padding-top: 10px;
            border-top: 1px solid var(--border);
            margin-top: 10px;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
        }}

        /* 2-Column Grids */
        .grid-2 {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 24px;
            margin-bottom: 24px;
        }}
        .grid-2 .panel {{ margin-bottom: 0; }}

        .grid-budget {{
            display: grid;
            grid-template-columns: 1.35fr 1fr;
            gap: 24px;
            align-items: start;
        }}
        .grid-forecast {{
            display: grid;
            grid-template-columns: 1.55fr 1fr;
            gap: 24px;
            align-items: start;
        }}

        /* Tables */
        .table-wrap {{
            overflow-x: auto;
            border: 1px solid var(--border);
            border-radius: 10px;
            background: var(--surface);
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.83rem;
        }}
        thead th {{
            background: var(--surface-alt);
            color: var(--muted);
            text-align: left;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 10px 12px;
            border-bottom: 1px solid var(--border);
        }}
        tbody td {{
            padding: 9px 12px;
            border-bottom: 1px solid var(--border);
            color: var(--text-secondary);
        }}
        tbody tr:last-child td {{ border-bottom: none; }}
        .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
        .strong {{ color: var(--text); font-weight: 600; }}
        .pos {{ color: var(--emerald); font-weight: 600; }}
        .neg {{ color: var(--red); font-weight: 600; }}

        .tag {{
            font-size: 0.7rem;
            font-weight: 600;
            padding: 2px 7px;
            border-radius: 999px;
        }}
        .tag-core {{ background: var(--accent-bg); color: var(--accent); }}
        .tag-mid {{ background: var(--emerald-bg); color: var(--emerald); }}
        .tag-low {{ background: var(--surface-alt); color: var(--muted); }}

        /* Model Metrics Box */
        .metrics-strip {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 10px;
            margin-bottom: 14px;
        }}
        .metric-mini {{
            background: var(--surface-alt);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 10px 12px;
        }}
        .metric-mini span {{
            display: block;
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--muted);
            font-weight: 600;
        }}
        .metric-mini strong {{
            font-size: 1.05rem;
            color: var(--text);
            font-variant-numeric: tabular-nums;
        }}
        .side-note {{
            font-size: 0.8rem;
            color: var(--muted);
            margin-top: 12px;
            line-height: 1.5;
        }}

        /* Methodology Footer */
        .method-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 16px;
            margin-top: 12px;
        }}
        .method-card {{
            background: var(--surface-alt);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 14px 16px;
        }}
        .method-card h3 {{
            font-size: 0.82rem;
            font-weight: 700;
            color: var(--text);
            margin-bottom: 6px;
        }}
        .method-card p {{
            font-size: 0.8rem;
            color: var(--text-secondary);
        }}
        .footer-sign {{
            text-align: center;
            font-size: 0.8rem;
            color: var(--muted);
            margin-top: 28px;
        }}

        .chart-box {{ width: 100%; }}

        @media (max-width: 1120px) {{
            .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .findings-grid, .grid-2, .grid-budget, .grid-forecast, .method-grid {{
                grid-template-columns: 1fr;
            }}
        }}
        @media (max-width: 640px) {{
            .kpi-grid {{ grid-template-columns: 1fr; }}
            .hero {{ padding: 20px; }}
            .panel {{ padding: 18px; }}
        }}
        @media print {{
            .topbar {{ display: none; }}
            body {{ background: #FFFFFF; color: #0F172A; }}
            .panel, .kpi-card, .hero, .finding-card {{
                box-shadow: none;
                break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
    <header class="topbar">
        <div class="topbar-inner">
            <div class="brand">
                <span class="brand-mark"></span>
                <span>Macro Analytics Brasil &middot; Salário Mínimo</span>
            </div>
            <nav class="nav-links">
                <a href="#resumo">Resumo</a>
                <a href="#poder-compra">Poder de Compra</a>
                <a href="#ciclos-cesta">Ciclos &amp; Cesta</a>
                <a href="#orcamento">Orçamento POF</a>
                <a href="#projecao">Projeção 12M</a>
                <a href="#metodologia">Metodologia</a>
            </nav>
            <div class="actions">
                <button class="btn" id="themeToggle" type="button">Tema Escuro</button>
                <button class="btn btn-primary" type="button" onclick="window.print()">Exportar PDF</button>
            </div>
        </div>
    </header>

    <main class="container">
        <!-- HERO EXECUTIVO -->
        <section class="hero" id="resumo">
            <span class="eyebrow">Relatório Executivo de Macroeconomia &amp; Data Science</span>
            <h1>Análise do Poder de Compra do Salário Mínimo no Brasil</h1>
            <p class="hero-subtitle">
                Avaliação longitudinal de 26 anos sobre a evolução nominal e real do salário mínimo (deflacionado pelo IPCA),
                pressão estrutural da cesta básica (DIEESE), decomposição do orçamento familiar (POF/IBGE) e projeção
                econométrica de 12 meses via suavização exponencial de Holt-Winters.
            </p>
            <div class="meta-bar">
                <span><strong>Autora:</strong> Vanessa de Carvalho Faria</span>
                <span><strong>Série Histórica:</strong> {data_inicio} a {data_fim} ({len(df_m)} meses)</span>
                <span><strong>Horizonte Preditivo:</strong> {prev_inicio_dt} a {prev_fim_dt}</span>
                <span><strong>Fontes Oficiais:</strong> BCB (SGS), IBGE (IPCA &amp; POF), DIEESE</span>
            </div>
        </section>

        <!-- KPI STRIP -->
        <section class="kpi-grid" aria-label="Indicadores-chave">
            <article class="kpi-card">
                <span class="kpi-label">Salário Mínimo Nominal</span>
                <div class="kpi-value">{fmt_brl(sm_atual)}</div>
                <div class="kpi-footer">
                    <span class="pill pill-blue">{fmt_pct(ganho_nominal_pct, 1, signed=True)} vs. {data_inicio}</span>
                    <span class="kpi-sub">Referência: {data_fim} (início: {fmt_brl(sm_inicio, 0)})</span>
                </div>
            </article>

            <article class="kpi-card">
                <span class="kpi-label">Poder de Compra Real</span>
                <div class="kpi-value">{fmt_brl(real_atual)}</div>
                <div class="kpi-footer">
                    <span class="pill pill-green">{fmt_pct(ganho_real_pct, 1, signed=True)} real (base 2000)</span>
                    <span class="kpi-sub">IPCA acumulado: {fmt_pct(ipca_acum_pct, 1, signed=True)}</span>
                </div>
            </article>

            <article class="kpi-card">
                <span class="kpi-label">Variação Real (12 Meses)</span>
                <div class="kpi-value">{fmt_pct(var_yoy_atual, 2, signed=True)}</div>
                <div class="kpi-footer">
                    <span class="pill {'pill-green' if var_yoy_atual >= 0 else 'pill-red'}">{'Ganho acima da inflação' if var_yoy_atual >= 0 else 'Perda real no período'}</span>
                    <span class="kpi-sub">Pico real: {fmt_brl(pico_real_val)} ({pico_real_dt})</span>
                </div>
            </article>

            <article class="kpi-card">
                <span class="kpi-label">Cesta Básica / Salário</span>
                <div class="kpi-value">{fmt_pct(perc_cesta_atual)}</div>
                <div class="kpi-footer">
                    <span class="pill pill-amber">{meses_acima_50} de {len(df_c)} meses ≥ 50%</span>
                    <span class="kpi-sub">Custo: {fmt_brl(cesta_atual)} &middot; Sobra: {fmt_brl(sobra_atual)}</span>
                </div>
            </article>

            <article class="kpi-card">
                <span class="kpi-label">Projeção Real ({prev_fim_dt})</span>
                <div class="kpi-value">{fmt_brl(prev_fim_val)}</div>
                <div class="kpi-footer">
                    <span class="pill pill-blue">{fmt_pct(prev_delta_pct, 2, signed=True)} em 12 meses</span>
                    <span class="kpi-sub">Faixa ±5%: {fmt_brl(prev_fim_inf, 0)} – {fmt_brl(prev_fim_sup, 0)}</span>
                </div>
            </article>
        </section>

        <!-- PRINCIPAIS ACHADOS -->
        <section class="findings-grid" aria-label="Principais achados executivos">
            <div class="finding-card">
                <div class="finding-title">1. Ilusão Nominal vs. Ganho Real</div>
                <p class="finding-text">
                    Embora o salário nominal tenha multiplicado <strong>{sm_atual / sm_inicio:.1f}x</strong> desde 2000,
                    o IPCA acumulou <strong>{fmt_pct(ipca_acum_pct, 1, signed=True)}</strong>. Como resultado,
                    <strong>{fmt_pct(corrosao_pct)}</strong> do valor nominal de hoje representa recomposição inflacionária — o ganho real líquido foi de <strong>{fmt_pct(ganho_real_pct, 1, signed=True)}</strong>.
                </p>
            </div>
            <div class="finding-card warn">
                <div class="finding-title">2. Rigidez do Orçamento Básico</div>
                <p class="finding-text">
                    Habitação, Alimentação e Transporte consomem <strong>{fmt_pct(top3_pct)} ({fmt_brl(top3_val)})</strong> de 1 SM,
                    restando apenas <strong>{fmt_pct(lazer_pct)} ({fmt_brl(lazer_val)})</strong> para Lazer. A cesta básica atingiu pico de
                    <strong>{fmt_pct(pico_cesta_pct)}</strong> em {pico_cesta_dt} e superou 50% em <strong>{fmt_pct(pct_meses_acima_50)}</strong> dos meses desde 2015.
                </p>
            </div>
            <div class="finding-card ok">
                <div class="finding-title">3. Trajetória Projetada (Holt-Winters)</div>
                <p class="finding-text">
                    O modelo aditivo sazonal (<em>s = 12</em>) aponta manutenção da trajetória de recuperação real até {prev_fim_dt},
                    atingindo <strong>{fmt_brl(prev_fim_val)}</strong> em reais de 2000 (<strong>{fmt_pct(prev_delta_pct, 2, signed=True)}</strong>),
                    com erro percentual médio histórico (MAPE) de <strong>{mape_txt}</strong>.
                </p>
            </div>
        </section>

        <!-- GRÁFICO 1: NOMINAL VS REAL -->
        <section class="panel" id="poder-compra">
            <div class="panel-header">
                <div>
                    <div class="panel-kicker">01 &middot; Série Histórica Longitudinal</div>
                    <h2>Salário Mínimo Nominal vs. Poder de Compra Real (Base Jan/2000)</h2>
                    <p class="panel-desc">
                        Comparação entre o valor de face recebido pelo trabalhador (azul) e seu equivalente em poder de compra
                        constante de janeiro de 2000 após deflação mensal pelo IPCA (verde). Use os seletores de janela acima do gráfico para inspecionar subperíodos.
                    </p>
                </div>
            </div>
            <div id="chart-nominal-real" class="chart-box"></div>
            <div class="panel-source">
                <span>Fontes: Banco Central do Brasil (SGS) e IBGE (IPCA). Deflação em moeda constante de Jan/2000.</span>
                <span>Observações: {len(df_m)} meses ({data_inicio} – {data_fim})</span>
            </div>
        </section>

        <!-- GRÁFICOS 2 E 3: CICLOS YOY + CESTA BÁSICA -->
        <section class="grid-2" id="ciclos-cesta">
            <article class="panel">
                <div class="panel-header">
                    <div>
                        <div class="panel-kicker">02 &middot; Dinâmica de Valorização</div>
                        <h2>Variação Real Interanual (YoY %)</h2>
                        <p class="panel-desc">
                            Taxa de ganho (verde) ou perda (vermelho) do salário real em relação ao mesmo mês do ano anterior,
                            evidenciando os ciclos de política de valorização e de estagnação inflacionária.
                        </p>
                    </div>
                </div>
                <div id="chart-yoy" class="chart-box"></div>
                <div class="panel-source">
                    <span>Cálculo: variação percentual de 12 meses sobre a série deflacionada pelo IPCA.</span>
                </div>
            </article>

            <article class="panel">
                <div class="panel-header">
                    <div>
                        <div class="panel-kicker">03 &middot; Pressão Alimentar (DIEESE)</div>
                        <h2>Comprometimento do Salário pela Cesta Básica (%)</h2>
                        <p class="panel-desc">
                            Percentual da renda mensal de 1 SM absorvido pela cesta básica. A linha tracejada marca o limiar crítico de 50%,
                            ultrapassado em {meses_acima_50} meses desde 2015.
                        </p>
                    </div>
                </div>
                <div id="chart-cesta" class="chart-box"></div>
                <div class="panel-source">
                    <span>Fonte: DIEESE (2015–2024) + atualização mensal via IPCA oficial ({data_cesta_fim}).</span>
                </div>
            </article>
        </section>

        <!-- GRÁFICO 4: ORÇAMENTO FAMILIAR POF -->
        <section class="panel" id="orcamento">
            <div class="panel-header">
                <div>
                    <div class="panel-kicker">04 &middot; Decomposição Orçamentária</div>
                    <h2>Alocação Estimada de 1 Salário Mínimo ({fmt_brl(sm_atual)}) por Categoria (POF/IBGE)</h2>
                    <p class="panel-desc">
                        Aplicação dos pesos oficiais da Pesquisa de Orçamentos Familiares (POF/IBGE) sobre o piso nacional vigente.
                        As três categorias essenciais (Habitação, Alimentação e Transporte) absorvem <strong>{fmt_pct(top3_pct)}</strong> do orçamento mensal.
                    </p>
                </div>
            </div>
            <div class="grid-budget">
                <div id="chart-pof" class="chart-box"></div>
                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Categoria de Despesa</th>
                                <th>Grupo</th>
                                <th class="num">Peso</th>
                                <th class="num">Valor Mensal</th>
                            </tr>
                        </thead>
                        <tbody>
                            {''.join(pof_rows_html)}
                        </tbody>
                    </table>
                </div>
            </div>
            <div class="panel-source">
                <span>Fonte: IBGE — Pesquisa de Orçamentos Familiares (POF), aplicada ao SM vigente ({fmt_brl(sm_atual)}).</span>
                <span>Total alocado: 100,0% ({fmt_brl(sm_atual)})</span>
            </div>
        </section>

        <!-- GRÁFICO 5: PROJEÇÃO HOLT-WINTERS -->
        <section class="panel" id="projecao">
            <div class="panel-header">
                <div>
                    <div class="panel-kicker">05 &middot; Modelagem de Séries Temporais</div>
                    <h2>Projeção de Poder de Compra Real para 12 Meses (Holt-Winters)</h2>
                    <p class="panel-desc">
                        Suavização Exponencial Tripla com tendência aditiva e sazonalidade anual (<em>s = 12</em>) calibrada com
                        toda a série histórica (2000–2026). A faixa sombreada representa uma margem de sensibilidade de ±5%.
                    </p>
                </div>
            </div>
            <div class="grid-forecast">
                <div id="chart-previsao" class="chart-box"></div>
                <div>
                    <div class="metrics-strip">
                        <div class="metric-mini">
                            <span>MAPE (Ajuste)</span>
                            <strong>{mape_txt}</strong>
                        </div>
                        <div class="metric-mini">
                            <span>MAE (Base 2000)</span>
                            <strong>{mae_txt}</strong>
                        </div>
                        <div class="metric-mini">
                            <span>RMSE (Base 2000)</span>
                            <strong>{rmse_txt}</strong>
                        </div>
                    </div>
                    <div class="table-wrap">
                        <table>
                            <thead>
                                <tr>
                                    <th>Mês Projetado</th>
                                    <th class="num">Central</th>
                                    <th class="num">Faixa (±5%)</th>
                                    <th class="num">vs. Atual</th>
                                </tr>
                            </thead>
                            <tbody>
                                {''.join(prev_rows_html)}
                            </tbody>
                        </table>
                    </div>
                    <p class="side-note">
                        <strong>Nota de governança do modelo:</strong> Projeções baseadas em padrões históricos capturam a sazonalidade
                        dos reajustes de janeiro e a corrosão mensal ao longo do ano, mas não antecipam choques fiscais ou mudanças
                        discricionárias na regra de valorização do salário mínimo.
                    </p>
                </div>
            </div>
            <div class="panel-source">
                <span>Modelo: statsmodels ExponentialSmoothing (trend='add', seasonal='add', seasonal_periods=12).</span>
                <span>Treino: {hw_metrics['n_obs']} meses &middot; Horizonte: 12 meses ({prev_inicio_dt} – {prev_fim_dt})</span>
            </div>
        </section>

        <!-- METODOLOGIA & GOVERNANÇA -->
        <section class="panel" id="metodologia">
            <div class="panel-kicker">06 &middot; Metodologia &amp; Qualidade dos Dados</div>
            <h2>Arquitetura Analítica e Fontes Públicas</h2>
            <div class="method-grid">
                <div class="method-card">
                    <h3>Deflação pelo IPCA</h3>
                    <p>Série mensal de SM sincronizada ao índice acumulado do IPCA (IBGE/BCB), normalizado com base 1,00 em Jan/2000: <code>SM_real = SM_nom / Indice_base</code>.</p>
                </div>
                <div class="method-card">
                    <h3>Cesta Básica (DIEESE)</h3>
                    <p>Histórico oficial do DIEESE (2015–2024) estendido até {data_cesta_fim} pela variação mensal do IPCA e dividido pelo salário mínimo vigente em cada competência.</p>
                </div>
                <div class="method-card">
                    <h3>Orçamento (POF/IBGE)</h3>
                    <p>Estrutura percentual das despesas familiares brasileiras aplicada diretamente sobre o piso vigente ({fmt_brl(sm_atual)}) para estimativa de alocação mensal.</p>
                </div>
                <div class="method-card">
                    <h3>Previsão Holt-Winters</h3>
                    <p>Suavização exponencial tripla aditiva estimada por máxima verossimilhança em {hw_metrics['n_obs']} observações mensais, auditada via MAE, RMSE e MAPE.</p>
                </div>
            </div>
        </section>

        <p class="footer-sign">
            Projeto de Portfólio &middot; Análise de Dados &amp; Ciência de Dados &middot; Vanessa de Carvalho Faria
        </p>
    </main>

    <script>
        const CHARTS = {charts_json};
        const PLOT_CONFIG = {{
            responsive: true,
            displayModeBar: true,
            displaylogo: false,
            modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d']
        }};

        function getThemeColors(theme) {{
            if (theme === 'dark') {{
                return {{
                    text: '#CBD5E1',
                    muted: '#94A3B8',
                    grid: '#1F2937',
                    axis: '#334155',
                    btnBg: '#1E293B',
                    btnActive: '#3B82F6',
                    annotBg: 'rgba(17, 24, 39, 0.90)'
                }};
            }}
            return {{
                text: '#334155',
                muted: '#64748B',
                grid: '#E2E8F0',
                axis: '#CBD5E1',
                btnBg: '#F1F5F9',
                btnActive: '#1D4ED8',
                annotBg: 'rgba(255, 255, 255, 0.90)'
            }};
        }}

        function renderAllCharts(theme) {{
            const c = getThemeColors(theme);
            Object.entries(CHARTS).forEach(([id, fig]) => {{
                const layout = JSON.parse(JSON.stringify(fig.layout || {{}}));
                layout.font = Object.assign({{}}, layout.font, {{ color: c.text }});
                if (layout.xaxis) {{
                    layout.xaxis.linecolor = c.axis;
                    layout.xaxis.tickfont = Object.assign({{}}, layout.xaxis.tickfont, {{ color: c.text }});
                    if (layout.xaxis.showgrid) layout.xaxis.gridcolor = c.grid;
                    if (layout.xaxis.rangeselector) {{
                        layout.xaxis.rangeselector.bgcolor = c.btnBg;
                        layout.xaxis.rangeselector.activecolor = c.btnActive;
                        layout.xaxis.rangeselector.font = {{ size: 11, color: c.text }};
                    }}
                }}
                if (layout.yaxis) {{
                    layout.yaxis.gridcolor = c.grid;
                    layout.yaxis.tickfont = Object.assign({{}}, layout.yaxis.tickfont, {{ color: c.text }});
                    if (layout.yaxis.title && layout.yaxis.title.font) {{
                        layout.yaxis.title.font.color = c.muted;
                    }}
                }}
                if (Array.isArray(layout.annotations)) {{
                    layout.annotations.forEach(a => {{
                        if (a.bgcolor) a.bgcolor = c.annotBg;
                    }});
                }}
                Plotly.react(id, fig.data, layout, PLOT_CONFIG);
            }});
        }}

        renderAllCharts('light');

        const toggleBtn = document.getElementById('themeToggle');
        toggleBtn.addEventListener('click', () => {{
            const root = document.documentElement;
            const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
            root.setAttribute('data-theme', next);
            toggleBtn.textContent = next === 'dark' ? 'Tema Claro' : 'Tema Escuro';
            renderAllCharts(next);
        }});
    </script>
</body>
</html>
"""

    caminho_principal = os.path.join(OUTPUT_DIR, "dashboard_salario_minimo.html")
    caminho_legado = os.path.join(OUTPUT_DIR, "dashboard_destiny.html")

    for caminho in (caminho_principal, caminho_legado):
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(html_template)

    print(f"Dashboard executivo salvo em: {caminho_principal}")
    print(f"Cópia de compatibilidade atualizada em: {caminho_legado}")


if __name__ == "__main__":
    criar_dashboard()
