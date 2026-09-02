"""
run_all.py — Executa toda a pipeline da Missão 01 em sequência.
"""
import subprocess
import sys
import os

SCRIPTS = [
    "src/01_coleta_dados.py",
    "src/02_analise_eda.py",
    "src/03_previsao_holt_winters.py",
    "src/04_dashboard.py",
]

if __name__ == "__main__":
    base = os.path.dirname(__file__)
    print("🔴 DESTINY — EXECUTANDO PIPELINE COMPLETA")
    print("=" * 60)
    for script in SCRIPTS:
        path = os.path.join(base, script)
        print(f"\n▶  {script}")
        print("-" * 40)
        result = subprocess.run([sys.executable, path], cwd=base)
        if result.returncode != 0:
            print(f"❌ Erro em {script}. Pipeline interrompida.")
            sys.exit(1)
    print("\n" + "=" * 60)
    print("🔴 Missão completa! Abra outputs/dashboard_destiny.html")
