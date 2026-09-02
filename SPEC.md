# 🐱 Projetogata — Documento de Especificação (SPEC)

Este documento serve como fonte da verdade para a série **Projetogata**, delineando os objetivos, a estrutura conceitual e narrativa, e os próximos passos para os projetos incluídos. Será atualizado conforme avançarmos.

## 1. Visão Geral

O **Projetogata** é uma série de pequenos projetos de Data Science e Inteligência Artificial voltados para o mercado financeiro (e outros domínios de alto impacto).
O principal objetivo é criar um portfólio diferenciado para o LinkedIn que não apresente apenas "código frio", mas sim narrativas reais, análises visuais impressionantes e que resolva problemas práticos, destacando habilidades preditivas e analíticas.

Para se diferenciar dos clichês, cada análise é guiada por uma personagem (OC — Original Character), agregando *storytelling* à ciência de dados.

## 2. As Protagonistas (As 3 Espiãs)

A narrativa é dividida entre três personagens (agentes) com abordagens analíticas diferentes:

| Agente | Cor Representativa | Personalidade e Estilo Analítico | Referência Conceitual |
|--------|---------------------|----------------------------------|------------------------|
| 🔴 **Destiny** | Vermelho (#DC2626) | Ousada, implacável na busca pelos fatos. Foca no impacto da vida real e não tem medo de números duros. | **Destino** — ela segue a trilha dos dados até as últimas consequências. |
| 🟢 **Una** | Verde (#10B981) | Calma, metódica, precisa. A rainha da limpeza de dados e de modelos estatísticos robustos. | **Ubuntu** — Filosofia de comunidade e interconexão (sistemas base). |
| 🟣 **Tay** | Roxo (#9333EA) | Criativa, pensa fora da caixa. Especialista em IA Generativa, LLMs e soluções não convencionais. | **Tay** — A famosa (e infame) IA da Microsoft, símbolo do inexplorado. |

## 3. Estrutura dos Projetos

A arquitetura do diretório será modular, onde cada missão (projeto) é totalmente contida, garantindo que recrutadores possam avaliar cada repositório de forma independente.

```text
projetogata/
├── 01-salario-minimo-brasil/   (Concluído - Agente: Destiny)
├── 02-.../                     (A definir - Agente: Una)
├── 03-.../                     (A definir - Agente: Tay)
├── SPEC.md                     <- (Você está aqui)
└── TECH_STACK.md
```

## 4. Histórico de Missões

### 🔴 Missão 01: "Salário Mínimo" (Destiny)
- **Status:** Finalizada.
- **Tese:** É possível sobreviver com um salário mínimo no Brasil? Para onde vai esse dinheiro e como a inflação afeta o poder de compra real?
- **Desdobramento Analítico:** 
  1. Extração de dados da API do Banco Central (Série histórica do Salário Mínimo e IPCA) e IBGE/DIEESE.
  2. EDA (Exploratory Data Analysis) revelando a disparidade do ganho nominal vs. ganho real.
  3. Previsão de perda/ganho de poder de compra para os próximos 12 meses usando **Holt-Winters**.
  4. Geração de Dashboard HTML Interativo (Plotly).

### 🟢 Missão 02: (A definir)
- **Agente:** Una
- **Sugestão de Tema:** Detecção de Anomalias (Fraudes ou Erros) em transações financeiras usando `Isolation Forest` (como mencionado no artigo Substack).
- **Status:** Planejamento futuro.

### 🟣 Missão 03: (A definir)
- **Agente:** Tay
- **Sugestão de Tema:** Análise de sentimento do mercado financeiro ou leitura automatizada de relatórios usando LLMs / NLP.
- **Status:** Planejamento futuro.
