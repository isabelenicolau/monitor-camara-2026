# Monitor Legislativo 2026: Direitos das Mulheres e Pessoas Trans na Câmara dos Deputados

> **Pergunta central:** Entre as proposições legislativas de 2026 na Câmara dos Deputados, quantas tratam de direitos das mulheres, em que pé elas estão — e, olhando o conteúdo, estamos ganhando ou perdendo direitos?

## 1. Contexto e Objetivo

Projetos de lei sobre direitos das mulheres e pessoas trans costumam gerar alto volume de debate público, mas **volume de proposições não significa avanço real de direitos**. Uma parcela relevante pode ficar parada em comissões, ter caráter meramente simbólico ou até propor restrições.

Este projeto consome a **API de Dados Abertos da Câmara dos Deputados** com Python para:
1. Coletar e auditar o volume de proposições normativas (`PL`, `PLP` e `PEC`) registradas com `ano=2026`.
2. Classificar automaticamente os projetos em **6 subtemas** ligados a direitos das mulheres e identidade de gênero.
3. Verificar o andamento real (`statusProposicao`) apenas dos projetos filtrados.
4. Aplicar uma análise qualitativa em funil para responder se o saldo legislativo caminha para **ampliação**, **restrição** ou **estagnação**.

---

## 2. Metodologia e Qualidade de Dados (QA)

Para evitar conclusões distorcidas por ruído nos dados públicos, o projeto aplica critérios explícitos de recorte e validação:

### Recorte na API
* **Tipos incluídos:** `PL` (Projeto de Lei), `PLP` (Projeto de Lei Complementar) e `PEC` (Proposta de Emenda à Constituição).
* **Tipos excluídos:** Requerimentos (`REQ`), indicações (`INC`) e moções administrativas, que inflam o volume sem poder de criar ou alterar leis.

### Achado de Qualidade de Dados: `ano` vs. `dataApresentacao`
Durante o mapeamento inicial do endpoint `/api/v2/proposicoes?ano=2026`, foi identificado que a API retorna proposições antigas (ex.: apresentadas originalmente em 2005) que receberam nova numeração ou tramitação em 2026.

Em vez de descartar esses registros silenciosamente, o script cria uma flag separando:
* **Novas (2026):** `dataApresentacao` iniciada em `2026`.
* **Antigas reativadas/renumeradas:** `dataApresentacao` anterior a `2026`.

Essa separação permite observar se pautas históricas de direitos seguem voltando à fila sem aprovação ou se propostas restritivas antigas estão sendo resgatadas.

### Subtemas Mapeados
A classificação ocorre sobre a `ementa` normalizada (minúsculas, sem acentos) com travas de regex (`\b`) para evitar falsos positivos (como confundir `"trans"` com *"transporte"* ou *"transparência"*):

| Subtema | Foco da classificação |
| :--- | :--- |
| **Violência e Segurança** | Feminicídio, violência doméstica, Lei Maria da Penha, assédio, violência política de gênero e obstétrica |
| **Saúde e Dignidade** | Saúde da mulher, dignidade menstrual, endometriose, câncer de mama/colo do útero, menopausa e aborto |
| **Trabalho e Economia** | Igualdade salarial, licença-maternidade, gestantes/lactantes e trabalho doméstico |
| **Maternidade e Cuidado** | Mães solo, creche, amamentação e economia do cuidado |
| **Direitos e Representação** | Participação feminina, cota de gênero e direitos das mulheres em geral |
| **Pessoas Trans e Identidade de Gênero** | Mulheres trans, travestis, nome social, transfobia, retificação de registro e saúde trans |

### Classificação de Mérito ("Ganhando ou Perdendo?")
A API informa volume e status, mas não o impacto social da proposta. Por isso, o projeto usa uma **estratégia em funil**:
1. **Camada Macro (automatizada):** Volume total, distribuição por subtema e status de tramitação.
2. **Camada Micro (auditoria manual):** Classificação dos projetos que efetivamente avançaram de fase (mais uma amostra dos subtemas mais sensíveis) em 4 categorias:
   * **Ampliação / Proteção**
   * **Restrição / Retrocesso**
   * **Simbólico / Neutro**
   * **Ambíguo / Em análise**

---

## 3. Stack e Práticas de Engenharia / QA

* **Linguagem:** Python 3
* **Bibliotecas:** `requests` (consumo da API), `unicodedata` e `re` (normalização e filtro), `json`/`csv` (exportação), `pytest` (testes automatizados).
* **Boas práticas aplicadas:**
  * Paginação segura via array `links` (`rel == "next"`) com trava de segurança contra loops infinitos.
  * Leitura defensiva de JSON (`.get()`) para campos ausentes ou nulos.
  * Tratamento de `timeout`, códigos HTTP (`429`, `5xx`) e pausa curta entre requisições (*rate limiting*).
  * Consulta individual à `uri` (`/proposicoes/{id}`) executada **apenas** após o filtro de subtemas, evitando sobrecarga desnecessária na API.

---

## 4. Estrutura do Repositório

```text
monitor-camara-2026/
├── src/                # Coleta, normalização, classificação e consulta de tramitação
├── tests/              # Testes unitários e de validação defensiva com Pytest
├── data/               # Datasets exportados (JSON/CSV)
└── README.md