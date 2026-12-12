"""
Testes da projeção econométrica (Holt-Winters), dashboard executivo HTML e projeto Power BI (.pbip).
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUT_DIR = BASE_DIR / "outputs"


def test_previsao_csv_integrity_and_continuity():
    df = pd.read_csv(DATA_DIR / "previsao_poder_compra.csv", parse_dates=["data"])
    assert len(df) >= 24
    assert {"data", "valor", "tipo", "limite_superior", "limite_inferior"}.issubset(df.columns)
    hist = df[df["tipo"] == "histórico"]
    prev = df[df["tipo"] == "previsão"]
    assert len(hist) > 0 and len(prev) == 12
    assert prev["data"].min() > hist["data"].max()
    assert prev["valor"].notna().all()
    assert (prev["valor"] > 0).all()
    assert (prev["limite_superior"] >= prev["valor"]).all()
    assert (prev["valor"] >= prev["limite_inferior"]).all()


def test_dashboard_html_has_theme_toggle_and_plotly_charts():
    html = (OUT_DIR / "dashboard_salario_minimo.html").read_text(encoding="utf-8")
    assert len(html) > 50_000
    assert "chart-nominal-real" in html
    assert "chart-previsao" in html
    assert "window.print()" in html


def test_pbip_project_uses_dax_datatable_and_utf8_no_bom():
    pbip_dir = OUT_DIR / "powerbi_project"
    assert (pbip_dir / "SalarioMinimoBrasil.pbip").exists()
    pbism = json.loads((pbip_dir / "SalarioMinimoBrasil.SemanticModel" / "definition.pbism").read_text(encoding="utf-8"))
    assert pbism["version"] == "4.2"

    tables_dir = pbip_dir / "SalarioMinimoBrasil.SemanticModel" / "definition" / "tables"
    tmdl_files = list(tables_dir.glob("*.tmdl"))
    assert len(tmdl_files) == 4
    for f in tmdl_files:
        raw = f.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), f"BOM encontrado em {f.name}"
        text = raw.decode("utf-8")
        assert "= calculated" in text
        assert "DATATABLE(" in text
        assert "isNameInferred" in text
