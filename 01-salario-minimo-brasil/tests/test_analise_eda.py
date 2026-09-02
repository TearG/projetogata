import pytest
import pandas as pd
import importlib

eda = importlib.import_module("src.02_analise_eda")

def test_calcular_salario_real():
    """Garante que o poder de compra (salário real) não tenha erros matemáticos malucos."""
    
    # Mockando dados hipotéticos
    # SM começa em 100 e vai para 200
    df_sm = pd.DataFrame({
        'data': pd.to_datetime(['2000-01-01', '2001-01-01']),
        'salario_minimo': [100.0, 200.0]
    })
    
    # IPCA acumulado começa em 100 e vai para 150 (50% de inflação)
    df_ipca = pd.DataFrame({
        'data': pd.to_datetime(['2000-01-01', '2001-01-01']),
        'indice_acumulado': [100.0, 150.0]
    })
    
    df_result = eda.calcular_salario_real(df_sm, df_ipca)
    
    # O salário real de 2000 tem que ser 100
    assert df_result['salario_real'].iloc[0] == 100.0
    
    # O salário real de 2001 deve ser 200 / 1.5 = 133.33
    assert df_result['salario_real'].iloc[1] == pytest.approx(133.33, 0.01)

def test_enriquecer_cesta_basica_cruza_sm_corretamente():
    """Verifica se o percentual da cesta em relação ao SM é calculado de forma justa e histórica."""
    
    # Em um mês X, SM é 1000 e cesta é 500 (deve ser 50%)
    df_cesta = pd.DataFrame({
        'data': pd.to_datetime(['2024-01-01']),
        'cesta_basica': [500.0]
    })
    
    df_sm = pd.DataFrame({
        'data': pd.to_datetime(['2024-01-01']),
        'salario_minimo': [1000.0]
    })
    
    df_ipca = pd.DataFrame({
        'data': pd.to_datetime(['2024-01-01']),
        'ipca_mensal': [1.0]
    })
    
    df_result = eda.enriquecer_cesta_basica(df_cesta, df_sm, df_ipca, salvar=False)
    
    assert df_result['perc_salario'].iloc[0] == 50.0
