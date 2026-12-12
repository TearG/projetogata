import importlib
from unittest.mock import MagicMock, patch

import pytest

coleta = importlib.import_module("src.01_coleta_dados")


def test_coletar_salario_minimo_sucesso():
    """Garante que a coleta de salário mínimo trata os dados corretamente (Mock da API)."""
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {"data": "01/01/2000", "salario_minimo": "136.00"},
        {"data": "01/02/2000", "salario_minimo": "136.00"},
    ]

    with patch("requests.get", return_value=mock_response):
        df = coleta.coletar_salario_minimo()

    assert not df.empty, "DataFrame não deveria estar vazio"
    assert len(df) == 2, "Deveria ter 2 registros"
    assert "data" in df.columns
    assert "salario_minimo" in df.columns
    assert df["salario_minimo"].iloc[0] == 136.0


def test_coletar_salario_minimo_falha_api():
    """Testa se o script lida bem com a queda da API do BCB."""
    with patch("requests.get", side_effect=Exception("API Fora do Ar")):
        df = coleta.coletar_salario_minimo()

    assert df.empty, "Se a API falhar, deve retornar DataFrame vazio sem quebrar a execução"


def test_coletar_ipca_formato():
    """Garante que a coleta do IPCA calcula o índice acumulado base 100."""
    mock_response = MagicMock()
    # IPCA de 1% e 2%
    mock_response.json.return_value = [
        {"data": "01/01/2000", "ipca_mensal": "1.0"},
        {"data": "01/02/2000", "ipca_mensal": "2.0"},
    ]

    with patch("requests.get", return_value=mock_response):
        df = coleta.coletar_ipca()

    assert not df.empty
    assert "indice_acumulado" in df.columns
    # Mês 1: 100 * 1.01 = 101.0
    # Mês 2: 101.0 * 1.02 = 103.02
    assert df["indice_acumulado"].iloc[0] == pytest.approx(101.0)
    assert df["indice_acumulado"].iloc[1] == pytest.approx(103.02)
