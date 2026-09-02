"""
🔴 Missão Destiny — Análise Exploratória (EDA)
===============================================
"Os dados chegaram. Agora vou ler o que eles estão tentando me dizer."

Este módulo analisa os dados coletados para extrair insights sobre
a situação financeira de quem vive com 1 salário mínimo no Brasil.
"""

import pandas as pd
import numpy as np
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')


def calcular_salario_real(df_sm: pd.DataFrame, df_ipca: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula o poder de compra real do salário mínimo ao longo do tempo,
    deflacionando pelo IPCA. Base: janeiro de 2000.
    """
    print("🔴 Destiny: Calculando poder de compra real do salário mínimo...")

    # Garantir frequência mensal no salário mínimo (forward fill para meses sem mudança)
    df_sm = df_sm.set_index('data').resample('MS').ffill().reset_index()

    # Merge com IPCA
    df = pd.merge(
        df_sm,
        df_ipca[['data', 'indice_acumulado']],
        on='data',
        how='inner'
    )

    # Normalizar índice para base do primeiro valor
    df['indice_base'] = df['indice_acumulado'] / df['indice_acumulado'].iloc[0]
    df['salario_real'] = (df['salario_minimo'] / df['indice_base']).round(2)

    # Variação percentual em relação ao ano anterior
    df['var_anual_real'] = df['salario_real'].pct_change(12) * 100

    return df


def estatisticas_descritivas(df_merged: pd.DataFrame) -> dict:
    """Gera estatísticas-chave sobre o salário mínimo."""
    
    ultimo = df_merged.iloc[-1]
    primeiro = df_merged.iloc[0]
    
    stats = {
        'sm_atual_nominal': ultimo['salario_minimo'],
        'sm_atual_real': ultimo['salario_real'],
        'sm_inicio_nominal': primeiro['salario_minimo'],
        'sm_inicio_real': primeiro['salario_real'],
        'ganho_nominal_pct': (ultimo['salario_minimo'] / primeiro['salario_minimo'] - 1) * 100,
        'ganho_real_pct': (ultimo['salario_real'] / primeiro['salario_real'] - 1) * 100,
        'perda_poder_compra': (1 - ultimo['salario_real'] / ultimo['salario_minimo']) * 100,
    }
    
    print("\n📊 DESTINY — INTEL FINANCEIRO:")
    print(f"   Salário mínimo atual (nominal): R$ {stats['sm_atual_nominal']:.2f}")
    print(f"   Salário mínimo atual (real/2000): R$ {stats['sm_atual_real']:.2f}")
    print(f"   Crescimento nominal (2000–hoje): +{stats['ganho_nominal_pct']:.1f}%")
    print(f"   Crescimento real (descontando inflação): +{stats['ganho_real_pct']:.1f}%")
    print(f"   Perda de poder de compra pela inflação: {stats['perda_poder_compra']:.1f}%")
    
    return stats


def enriquecer_cesta_basica(df_cesta: pd.DataFrame, df_sm: pd.DataFrame, df_ipca: pd.DataFrame, salvar=True) -> pd.DataFrame:
    """Extrapola dados do DIEESE (pós-2024) usando IPCA e cruza com SM histórico."""
    print("🔴 Destiny: Extrapolando cesta básica e calculando comprometimento dinâmico...")
    
    last_sm_date = df_sm['data'].max()
    full_dates = pd.date_range(start=df_cesta['data'].min(), end=last_sm_date, freq='MS')
    
    df_c_ext = pd.DataFrame({'data': full_dates})
    df_c_ext = pd.merge(df_c_ext, df_cesta, on='data', how='left').set_index('data')
    df_ipca_idx = df_ipca.set_index('data')
    
    # Extrapolar meses faltantes com IPCA
    for date in df_c_ext[df_c_ext['cesta_basica'].isna()].index:
        prev_date = date - pd.DateOffset(months=1)
        if prev_date in df_c_ext.index and date in df_ipca_idx.index:
            df_c_ext.loc[date, 'cesta_basica'] = df_c_ext.loc[prev_date, 'cesta_basica'] * (1 + df_ipca_idx.loc[date, 'ipca_mensal'] / 100)
            
    df_c_ext = df_c_ext.reset_index()
    df_sm_resampled = df_sm.set_index('data').resample('MS').ffill().reset_index()
    
    # Merge com Salário Mínimo para % dinâmico
    df_c_ext = pd.merge(df_c_ext, df_sm_resampled[['data', 'salario_minimo']], on='data', how='left')
    df_c_ext['perc_salario'] = (df_c_ext['cesta_basica'] / df_c_ext['salario_minimo'] * 100).round(2)
    df_c_ext['cesta_basica'] = df_c_ext['cesta_basica'].round(2)
    
    if salvar:
        caminho = os.path.join(DATA_DIR, 'cesta_basica_enriquecida.csv')
        df_c_ext.to_csv(caminho, index=False)
        
    return df_c_ext

def analise_cesta_basica(df_cesta_enriquecida: pd.DataFrame, salario_atual: float) -> dict:
    """Analisa o comprometimento do salário com a cesta básica."""
    df_valida = df_cesta_enriquecida.dropna(subset=['cesta_basica', 'perc_salario'])
    ultimo = df_valida.iloc[-1]
    
    info = {
        'cesta_atual': ultimo['cesta_basica'],
        'perc_atual': ultimo['perc_salario'],
        'sobra': salario_atual - ultimo['cesta_basica'],
        'cesta_2015': df_cesta_enriquecida.iloc[0]['cesta_basica'],
        'perc_2015': df_cesta_enriquecida.iloc[0]['perc_salario'],
    }
    
    data_str = ultimo['data'].strftime('%Y') if hasattr(ultimo['data'], 'strftime') else 'Atual'
    
    print("\n🛒 DESTINY — ANÁLISE DA CESTA BÁSICA:")
    print(f"   Custo da cesta básica ({data_str}): R$ {info['cesta_atual']:.2f}")
    print(f"   Comprometimento do SM: {info['perc_atual']:.1f}%")
    print(f"   O que sobra depois da cesta: R$ {info['sobra']:.2f}")
    print(f"   Em 2015, a cesta custava R$ {info['cesta_2015']:.2f} ({info['perc_2015']:.1f}% do SM)")
    
    return info


if __name__ == "__main__":
    print("=" * 60)
    print("🔴 DESTINY — ANÁLISE EXPLORATÓRIA DOS DADOS")
    print("=" * 60)

    # Carregar dados
    df_sm = pd.read_csv(os.path.join(DATA_DIR, 'salario_minimo.csv'), parse_dates=['data'])
    df_ipca = pd.read_csv(os.path.join(DATA_DIR, 'ipca_historico.csv'), parse_dates=['data'])
    df_gastos = pd.read_csv(os.path.join(DATA_DIR, 'distribuicao_gastos.csv'))
    df_cesta = pd.read_csv(os.path.join(DATA_DIR, 'cesta_basica.csv'), parse_dates=['data'])

    # Análises
    df_merged = calcular_salario_real(df_sm, df_ipca)
    stats = estatisticas_descritivas(df_merged)
    
    df_cesta_enriquecida = enriquecer_cesta_basica(df_cesta, df_sm, df_ipca)
    info_cesta = analise_cesta_basica(df_cesta_enriquecida, stats['sm_atual_nominal'])

    # Salvar dataset enriquecido
    df_merged.to_csv(os.path.join(DATA_DIR, 'salario_real_historico.csv'), index=False)

    print("\n✅ Análise concluída. Dataset enriquecido salvo.")
    print("   Próxima etapa: poetry run python src/03_previsao_holt_winters.py")
