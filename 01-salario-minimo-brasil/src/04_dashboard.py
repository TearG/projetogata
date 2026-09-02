"""
🔴 Missão Destiny — Dashboard Interativo (Layout Separado)
=========================================
"Transformando dados em um relatório web limpo e direto."
"""

import pandas as pd
import plotly.graph_objects as go
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'outputs')
os.makedirs(OUTPUT_DIR, exist_ok=True)

COR_PRINCIPAL = "#3B82F6"
COR_DESTAQUE = "#8B5CF6"
COR_FUNDO = "#0F0F1A"
COR_CARD = "#1A1A2E"
COR_TEXTO = "#F1F5F9"
COR_VERDE = "#10B981"
COR_AMARELO = "#F59E0B"
COR_CINZA = "#64748B"

def configurar_layout(fig, titulo):
    """Aplica fundo transparente para herdar o CSS escuro, garantindo legibilidade."""
    fig.update_layout(
        title=dict(text=titulo, font=dict(size=18, color=COR_TEXTO)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="'Segoe UI', Arial, sans-serif", color=COR_TEXTO),
        margin=dict(t=60, b=40, l=40, r=40),
        hovermode="closest", # Tooltip individual (evita bug de fundo branco do x unified)
        hoverlabel=dict(
            bgcolor=COR_CARD,
            font=dict(color=COR_TEXTO)
        ),
        legend=dict(
            bgcolor='rgba(0,0,0,0)',
            font=dict(color=COR_TEXTO)
        )
    )
    fig.update_xaxes(gridcolor="#1E293B", linecolor="#334155", tickfont=dict(color=COR_TEXTO))
    fig.update_yaxes(gridcolor="#1E293B", linecolor="#334155", tickfont=dict(color=COR_TEXTO))
    return fig

def criar_dashboard():
    print("🔴 Destiny: Montando o dashboard em formato de relatório...")

    df_gastos = pd.read_csv(os.path.join(DATA_DIR, 'distribuicao_gastos.csv'))
    df_merged = pd.read_csv(os.path.join(DATA_DIR, 'salario_real_historico.csv'), parse_dates=['data'])
    df_prev = pd.read_csv(os.path.join(DATA_DIR, 'previsao_poder_compra.csv'), parse_dates=['data'])
    df_cesta = pd.read_csv(os.path.join(DATA_DIR, 'cesta_basica_enriquecida.csv'), parse_dates=['data'])

    df_hist_prev = df_prev[df_prev['tipo'] == 'histórico']
    df_futuro = df_prev[df_prev['tipo'] == 'previsão']
    df_m = df_merged[df_merged['data'] >= '2000-01-01']
    df_c = df_cesta[df_cesta['data'] >= '2015-01-01']

    # 1. PIZZA
    cores_pizza = ["#ef4444", "#f97316", "#f59e0b", "#84cc16", "#10b981", "#06b6d4", "#3b82f6", "#8b5cf6", "#d946ef"]
    fig1 = go.Figure(go.Pie(
        labels=df_gastos['Categoria'].tolist(), values=df_gastos['Percentual'].tolist(), hole=0.5,
        marker=dict(colors=cores_pizza), textinfo='label+percent',
        insidetextfont=dict(color="#0F0F1A"), # Fonte escura dentro da pizza
        outsidetextfont=dict(color=COR_TEXTO),
        hovertemplate="<b>%{label}</b><br>%{percent}<br>R$ %{customdata:.2f}<extra></extra>",
        customdata=df_gastos['Valor_R$'].tolist()
    ))
    sm_atual = df_m['salario_minimo'].iloc[-1]
    ano_atual = df_m['data'].iloc[-1].strftime('%Y')
    fig1.add_annotation(
        text=f"R$ {sm_atual:.0f}<br><span style='font-size:12px'>SM {ano_atual}</span>",
        x=0.5, y=0.5, showarrow=False, font=dict(size=18, color=COR_TEXTO), align="center"
    )
    configurar_layout(fig1, "💸 Distribuição dos Gastos (POF)")
    
    # 2. NOMINAL VS REAL
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=df_m['data'], y=df_m['salario_minimo'].tolist(), name='Nominal (R$)', 
        line=dict(color=COR_PRINCIPAL, width=2.5),
        hovertemplate="Nominal: R$ %{y:.0f}<extra></extra>"
    ))
    fig2.add_trace(go.Scatter(
        x=df_m['data'], y=df_m['salario_real'].tolist(), name='Real (base 2000)', 
        line=dict(color=COR_VERDE, width=2, dash='dash'),
        hovertemplate="Real: R$ %{y:.0f}<extra></extra>"
    ))
    configurar_layout(fig2, "📉 Poder de Compra Real vs. Aumento Nominal")

    # 3. PREVISÃO HOLT-WINTERS
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=df_hist_prev['data'], y=df_hist_prev['valor'].tolist(), name='Histórico', 
        line=dict(color=COR_PRINCIPAL, width=2),
        hovertemplate="R$ %{y:.0f}<extra></extra>"
    ))
    fig3.add_trace(go.Scatter(
        x=pd.concat([df_futuro['data'], df_futuro['data'].iloc[::-1]]),
        y=pd.concat([df_futuro['limite_superior'], df_futuro['limite_inferior'].iloc[::-1]]).tolist(),
        fill='toself', fillcolor='rgba(59, 130, 246, 0.15)', line=dict(color='rgba(255,255,255,0)'),
        name='Incerteza', hoverinfo='skip'
    ))
    fig3.add_trace(go.Scatter(
        x=df_futuro['data'], y=df_futuro['valor'].tolist(), name='Previsão (12 meses)', 
        line=dict(color=COR_AMARELO, width=2.5, dash='dot'),
        hovertemplate="Previsão: R$ %{y:.0f}<extra></extra>"
    ))
    configurar_layout(fig3, "🔮 Previsão de Compra Futura (Holt-Winters)")

    # 4. CESTA BASICA
    fig4 = go.Figure()
    fig4.add_trace(go.Scatter(
        x=df_c['data'], y=df_c['perc_salario'].tolist(), name='% do SM', 
        line=dict(color=COR_AMARELO, width=2.5), fill='tozeroy', fillcolor='rgba(245,158,11,0.15)',
        hovertemplate="Cesta: %{y:.1f}% do SM<extra></extra>"
    ))
    fig4.add_shape(type="line", x0=df_c['data'].min(), x1=df_c['data'].max(), y0=50, y1=50, line=dict(dash="dash", color="red", width=1.5))
    fig4.add_annotation(x=df_c['data'].max(), y=50, text="50% do Salário", showarrow=False, font=dict(color="red"), xanchor="right", yanchor="bottom")
    configurar_layout(fig4, "🛒 Peso da Cesta Básica no Salário (%)")

    # Gerar HTML unificado
    html_template = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Dashboard Destiny</title>
        <script src="https://cdn.plot.ly/plotly-2.24.1.min.js"></script>
        <style>
            body {{
                background-color: {COR_FUNDO};
                color: {COR_TEXTO};
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0; padding: 40px 20px;
            }}
            .container {{
                max-width: 1000px;
                margin: 0 auto;
            }}
            .header {{
                text-align: center; margin-bottom: 50px;
            }}
            .header h1 {{ color: #EF4444; font-size: 2.5rem; margin-bottom: 5px; }}
            .header p {{ color: {COR_CINZA}; font-size: 1.1rem; }}
            .section {{
                background-color: {COR_CARD};
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 40px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            }}
            .desc {{
                font-size: 1.05rem; line-height: 1.6; margin-bottom: 20px; color: #cbd5e1;
            }}
            .desc b {{ color: {COR_PRINCIPAL}; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔴 MISSÃO DESTINY</h1>
                <p>O Raio-X do Salário Mínimo no Brasil | Protocolo IA: Investigando Dados</p>
            </div>

            <div class="section">
                <div class="desc">
                    Nesta análise, cruzamos a <b>POF (Pesquisa de Orçamentos Familiares) do IBGE</b> com o valor do salário atual. Note como a habitação e alimentação já comprometem mais da metade da renda básica.
                </div>
                {fig1.to_html(full_html=False, include_plotlyjs=False)}
            </div>

            <div class="section">
                <div class="desc">
                    O <b>Poder de Compra Real</b> é o salário mínimo deflacionado pelo IPCA (base ano 2000). Enquanto o governo anuncia que o salário nominal subiu milhares de %, o ganho real foi absurdamente menor.
                </div>
                {fig2.to_html(full_html=False, include_plotlyjs=False)}
            </div>

            <div class="section">
                <div class="desc">
                    Usamos um modelo estatístico <b>Holt-Winters</b> treinado com 24 anos de dados para prever a tendência dos próximos 12 meses. O amarelo mostra o caminho mais provável.
                </div>
                {fig3.to_html(full_html=False, include_plotlyjs=False)}
            </div>

            <div class="section">
                <div class="desc">
                    Cruzando a série do <b>DIEESE</b> com os salários vigentes, vemos o perigo iminente: a cesta básica está encostando (e em alguns momentos já superou) a marca de <b>50%</b> da renda total de quem ganha 1 SM.
                </div>
                {fig4.to_html(full_html=False, include_plotlyjs=False)}
            </div>
        </div>
    </body>
    </html>
    """

    caminho_html = os.path.join(OUTPUT_DIR, 'dashboard_destiny.html')
    with open(caminho_html, 'w', encoding='utf-8') as f:
        f.write(html_template)

    print(f"\n✅ Dashboard relatório salvo em: {caminho_html}")

if __name__ == "__main__":
    criar_dashboard()
