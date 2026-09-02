# Guia de Estudos — Missão 01 (Salário Mínimo)

Este documento foi criado para servir como base de estudos. Você pode copiar o conteúdo abaixo e colar no ChatGPT, Claude ou na própria Gemini (versão conversacional) com o seguinte prompt sugerido:

> *"Sou uma desenvolvedora e cientista de dados e acabo de construir um projeto com a stack abaixo. Atue como meu tutor sênior e me teste sobre os conceitos dessas bibliotecas. Faça uma pergunta por vez, do nível básico ao avançado."*

---

## 🛠️ Tecnologias e Conceitos para Estudar

### 1. `poetry` (Gerenciador de Dependências)
- **O que faz:** Substitui o `pip` e o `requirements.txt`. Cria o ambiente virtual automaticamente e trava as versões exatas no `poetry.lock`.
- **Conceitos para estudar:** 
  - Qual a diferença entre `pyproject.toml` e `requirements.txt`?
  - O que é resolução de dependências determinística?
  - Para que serve o `poetry add --group dev` (que usamos no pytest)?

### 2. `requests` (Consumo de APIs)
- **O que faz:** Faz requisições HTTP para a API pública do Banco Central.
- **Conceitos para estudar:**
  - O que é um método `GET`?
  - Como tratar exceções de rede (`response.raise_for_status()`)?
  - Como lidar com o formato `JSON` retornado por uma API?

### 3. `pandas` e `numpy` (Exploração e Engenharia de Dados)
- **O que faz:** A espinha dorsal da análise. Usamos para cruzar os dados, limpar nulos, agrupar por mês e extrapolar os valores usando cálculo matemático.
- **Conceitos para estudar:**
  - Como funciona o `pd.merge()` (Inner, Left, Right)? Nós usamos para cruzar o salário com a inflação.
  - O que é o `.ffill()` (Forward Fill)? Usamos para preencher os meses em que o salário mínimo não teve aumento.
  - Como manipular o índice (`.set_index()` e `.reset_index()`) ao lidar com Séries Temporais (`datetime`)?

### 4. `statsmodels` — Holt-Winters (Séries Temporais e Previsão)
- **O que faz:** O cérebro preditivo do projeto. Analisa o passado para tentar prever o futuro considerando tendência e sazonalidade.
- **Conceitos para estudar:**
  - O que é uma **Série Temporal**?
  - Qual a diferença entre **Tendência** (ex: a inflação sempre sobe) e **Sazonalidade** (ex: aumentos acontecem em janeiro/maio)?
  - O que são as métricas de erro **MAE** e **MAPE** (que o console imprimiu pra nós)?

### 5. `plotly.graph_objects` e `plotly.subplots` (Visualização)
- **O que faz:** Gera os dashboards iterativos que não dependem de um servidor e rodam puramente em HTML interativo.
- **Conceitos para estudar:**
  - Por que Plotly em vez de Matplotlib para dashboards web?
  - O que são `traces` (linhas/gráficos independentes) e como inseri-los em um `subplot`?
  - Como formatar texto de `hover` (`hovertemplate`) dinamicamente?

### 6. `pytest` e `pytest-mock` (Qualidade e QA)
- **O que faz:** Testa o código de forma automatizada e simula quedas de servidor.
- **Conceitos para estudar:**
  - O que é a prática de **Mocking** num teste unitário? (Nós mentimos para o código fingindo que o BCB caiu).
  - O que é um Teste Unitário vs Teste de Integração?
  - Como o comando `assert` garante a confiabilidade da matemática do projeto?

---
*💡 Dica da Destiny: Não tente decorar os comandos. Foque em entender **o problema** que cada biblioteca resolve.*
