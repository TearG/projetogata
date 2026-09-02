# 🔴 Missão 01 — Salário Mínimo Brasil
### *Agente: Destiny | Protocolo IA: Investigando Dados*

---

> **Relatório de Missão — Destiny**  
> *"Recebi a missão mais importante da minha carreira: descobrir o que os dados revelam sobre quem sobrevive com R$1.518 por mês no Brasil. Não é uma planilha. É a vida real de milhões de pessoas. Vamos fundo."*

---

## 🎯 Objetivo da Missão

Investigar, com dados públicos reais, a situação financeira de uma brasileira que recebe **1 salário mínimo** (~R$1.518/mês em 2024), revelando:

- Onde vai cada real do salário mínimo
- Como a inflação corrói o poder de compra ao longo do tempo
- Uma **projeção preditiva para os próximos 12 meses** usando o modelo Holt-Winters

---

## 📊 Fontes de Dados Públicos

| Fonte | O que fornece | API |
|-------|--------------|-----|
| **IBGE SIDRA** | IPCA por categoria de gasto | `https://servicodados.ibge.gov.br/api/v3/` |
| **DIEESE** | Custo da cesta básica histórico | Tabela pública |
| **Banco Central** | Histórico de inflação e salário mínimo | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{cod}/dados` |
| **IBGE POF** | Distribuição de gastos das famílias | Dataset público |

---

## 🛠️ Como Executar

```bash
# 1. Instalar dependências
poetry install

# 2. Coletar os dados
poetry run python src/01_coleta_dados.py

# 3. Análise exploratória
poetry run python src/02_analise_eda.py

# 4. Modelo preditivo Holt-Winters
poetry run python src/03_previsao_holt_winters.py

# 5. Gerar dashboard interativo
poetry run python src/04_dashboard.py
# → Abre o arquivo dashboard_destiny.html no navegador
```

---

## 📁 Estrutura do Projeto

```
01-salario-minimo-brasil/
├── src/
│   ├── 01_coleta_dados.py          # Busca dados nas APIs públicas
│   ├── 02_analise_eda.py           # Análise exploratória
│   ├── 03_previsao_holt_winters.py # Modelo preditivo
│   └── 04_dashboard.py             # Dashboard interativo Plotly
├── data/
│   └── (dados coletados serão salvos aqui)
├── outputs/
│   └── dashboard_destiny.html      # Dashboard final gerado
├── pyproject.toml
└── README.md
```

---

## 🔍 O Que o Dashboard Mostra

1. **Decomposição do Salário Mínimo** — gráfico de pizza com os gastos reais (aluguel, comida, transporte, saúde...)
2. **Histórico do Poder de Compra (2015–2024)** — salário mínimo nominal vs. salário real deflacionado pelo IPCA
3. **Projeção Holt-Winters** — o que acontece com o poder de compra nos próximos 12 meses
4. **Cesta Básica vs. Salário** — % do salário mínimo consumido apenas pela cesta básica

---

## 💡 Técnicas Utilizadas

- `pandas` — manipulação dos dados históricos
- `statsmodels.tsa.holtwinters.ExponentialSmoothing` — modelo Holt-Winters para série temporal
- `plotly` — dashboard interativo em HTML
- APIs REST públicas — IBGE e Banco Central

---

*🔴 Destiny — "Os dados não mentem. Só quem não sabe lê-los."*  
*Parte do projeto [Projetogata](../README.md) | por Vanessa Faria*

#DataScience #FinancialAnalysis #Python #IBGEData #SalárioMínimo
