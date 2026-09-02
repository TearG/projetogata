"""
🔴 Missão Destiny — Previsão com Holt-Winters
===============================================
"Não basta olhar para o passado. Preciso saber o que vem pela frente."

Modelo Holt-Winters (Triple Exponential Smoothing) para prever
o poder de compra do salário mínimo nos próximos 12 meses.
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

from statsmodels.tsa.holtwinters import ExponentialSmoothing

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')


def preparar_serie(df: pd.DataFrame, coluna: str = 'salario_real') -> pd.Series:
    """Prepara a série temporal para o modelo."""
    serie = df.set_index('data')[coluna]
    serie.index = pd.DatetimeIndex(serie.index).to_period('M').to_timestamp()
    serie = serie.asfreq('MS')
    return serie


def treinar_holt_winters(serie: pd.Series, periodos_previsao: int = 12) -> tuple:
    """
    Treina o modelo Holt-Winters e gera previsão.
    Usa sazonalidade aditiva com período 12 (mensal/anual).
    """
    print("🔴 Destiny: Calibrando modelo Holt-Winters...")
    print(f"   Treinando com {len(serie)} meses de histórico...")
    print(f"   Prevendo os próximos {periodos_previsao} meses...")

    modelo = ExponentialSmoothing(
        serie,
        trend='add',
        seasonal='add',
        seasonal_periods=12,
        initialization_method='estimated'
    )

    resultado = modelo.fit(optimized=True)

    # Gerar previsão
    previsao = resultado.forecast(steps=periodos_previsao)

    # Métricas de ajuste
    fitted = resultado.fittedvalues
    mae = np.mean(np.abs(serie - fitted))
    mape = np.mean(np.abs((serie - fitted) / serie)) * 100

    print(f"   MAE (Erro Absoluto Médio): R$ {mae:.2f}")
    print(f"   MAPE (Erro Percentual): {mape:.2f}%")

    return resultado, previsao


def salvar_previsao(serie_historica: pd.Series, previsao: pd.Series) -> pd.DataFrame:
    """Consolida histórico e previsão em um único DataFrame."""

    df_hist = pd.DataFrame({
        'data': serie_historica.index,
        'valor': serie_historica.values,
        'tipo': 'histórico'
    })

    df_prev = pd.DataFrame({
        'data': previsao.index,
        'valor': previsao.values.round(2),
        'tipo': 'previsão'
    })

    df_completo = pd.concat([df_hist, df_prev], ignore_index=True)

    # Intervalo de confiança simples (±5% da previsão)
    df_completo['limite_superior'] = df_completo.apply(
        lambda r: r['valor'] * 1.05 if r['tipo'] == 'previsão' else None, axis=1
    )
    df_completo['limite_inferior'] = df_completo.apply(
        lambda r: r['valor'] * 0.95 if r['tipo'] == 'previsão' else None, axis=1
    )

    caminho = os.path.join(DATA_DIR, 'previsao_poder_compra.csv')
    df_completo.to_csv(caminho, index=False)
    
    print(f"\n📈 DESTINY — PREVISÃO PARA OS PRÓXIMOS 12 MESES:")
    for _, row in df_completo[df_completo['tipo'] == 'previsão'].iterrows():
        mes = row['data'].strftime('%b/%Y') if hasattr(row['data'], 'strftime') else str(row['data'])[:7]
        print(f"   {mes}: R$ {row['valor']:.2f}")

    return df_completo


if __name__ == "__main__":
    print("=" * 60)
    print("🔴 DESTINY — MODELO PREDITIVO HOLT-WINTERS")
    print("=" * 60)

    # Carregar dados enriquecidos
    caminho = os.path.join(DATA_DIR, 'salario_real_historico.csv')
    if not os.path.exists(caminho):
        print("❌ Execute primeiro: poetry run python src/02_analise_eda.py")
        exit(1)

    df = pd.read_csv(caminho, parse_dates=['data'])

    # Preparar série e treinar
    serie = preparar_serie(df, coluna='salario_real')
    resultado, previsao = treinar_holt_winters(serie, periodos_previsao=12)

    # Salvar previsão
    df_completo = salvar_previsao(serie, previsao)

    print("\n✅ Previsão concluída e salva em /data/")
    print("   Próxima etapa: poetry run python src/04_dashboard.py")
