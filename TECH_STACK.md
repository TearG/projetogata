# 🛠️ Projetogata — Tech Stack e Ferramentas

Este documento explica as escolhas tecnológicas e metodológicas feitas para construir a série **Projetogata**, detalhando *o quê* usamos e *por que* usamos.

## 1. Gestão de Dependências e Ambiente
**Ferramenta:** `Poetry`
- **Por quê:** O Poetry é a ferramenta moderna padrão para gerenciar dependências no ecossistema Python. Ao invés do tradicional (e confuso) `pip` + `requirements.txt`, o Poetry usa o `pyproject.toml` para travar dependências exatas (`poetry.lock`), o que garante que o código funcionará da mesma forma em qualquer máquina ou CI/CD (evitando o famoso "na minha máquina funciona").
- **No Projeto 01:** Configuramos `package-mode = false` para usar o Poetry apenas como gerenciador de ambiente virtual, ignorando a construção de pacotes wheel/sdist (já que é um projeto de análise de dados, não uma biblioteca pública).

## 2. Coleta de Dados e Integração (Data Engineering)
**Ferramentas:** `requests`, APIs REST (BCB, IBGE)
- **Por quê:** Em vez de usar CSVs estáticos (que ficam desatualizados e não demonstram habilidades reais no mercado), construímos scripts que buscam os dados **ao vivo** de APIs governamentais abertas.
- **Série BCB (Banco Central do Brasil):** Utilizamos a API oficial do BCB via JSON para puxar:
  - Série 1619: Salário Mínimo histórico.
  - Série 433: IPCA (Inflação) mensal.
- Demonstra: Consumo de APIs públicas, tratamento de JSON e requests HTTP em Python.

## 3. Manipulação e Análise Exploratória (EDA)
**Ferramentas:** `pandas`, `numpy`
- **Por quê:** São os pilares indiscutíveis da Ciência de Dados com Python.
- **Como usamos:** 
  - Limpeza de dados nulos (`dropna`).
  - Ajuste de índices de séries temporais.
  - Interseções (merge/join) entre bases diferentes (ex: salário vs. IPCA).
  - Cálculo acumulado (produto cumulativo) para calcular a corrosão do poder de compra pela inflação.

## 4. Modelagem e Análise Preditiva
**Ferramenta:** `statsmodels` (Modelo Holt-Winters)
- **Por quê:** Holt-Winters (Triple Exponential Smoothing) é excelente para séries temporais financeiras que possuem tendência (ex: crescimento contínuo da inflação) e sazonalidade (gastos de fim de ano, dissídios em meses específicos).
- **No Projeto 01:** Treinamos o modelo com a série real deflacionada para prever o poder de compra nos próximos 12 meses. O modelo gera limites de confiança (superior/inferior) essenciais para gestão de risco.

## 5. Visualização e Dashboard
**Ferramenta:** `plotly.graph_objects`, `plotly.subplots`
- **Por quê:** Gráficos estáticos (Matplotlib/Seaborn) são bons para notebooks, mas para impressionar em portfólios ou apresentações executivas, a interatividade é fundamental. O Plotly exporta diretamente para HTML independente (sem precisar hospedar um servidor Django/Flask/Streamlit), permitindo que qualquer recrutador ou leigo interaja com o gráfico (hover, zoom) com 2 cliques.
- **Estilo Visual:** Adotamos um tema Dark (*premium*) com uma paleta de cores customizada baseada na personalidade da agente Destiny (Vermelho/Cinza escuro).

## 6. Arquitetura do Código
- **Modularização:** Separamos a pipeline em etapas distintas (01_coleta, 02_eda, 03_previsao, 04_dashboard).
- **Por quê:** Isso simula um ambiente real de Engenharia de Dados (ETL). Um analista pode refazer apenas a EDA (etapa 02) sem precisar sobrecarregar a API pública com novos requests (etapa 01).
- **Pipeline Automatizada:** O script `run_all.py` atua como um maestro, orquestrando todo o fluxo de dados em sequência com validação de erros (`subprocess`).

---
**Nota sobre Manutenção:** Se um módulo falhar (ex: a API do Banco Central mudar), a falha será contida apenas no script `01_coleta_dados.py`, provando as boas práticas de separação de responsabilidades (SOLID).
