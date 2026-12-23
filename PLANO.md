# PLANO

Status: `[ ]` pendente · `[~]` em andamento · `[x]` feita · `[?]` aguardando revisão

## Fase 0 — Fundação `[x]`
- [x] `git init` na pasta (antes o repo era a home do usuário)
- [x] `CLAUDE.md` (≤60 linhas) e `PLANO.md`
- [x] Pastas: `.claude/skills/study-guide`, `.github`, `conceitos`, `decisoes`, `comum`,
      `projetos/_modelo`, `scripts`
- [x] Ok do usuário ("continue todas as fases")

## Fase 1 — Base de código `[x]`
- Confirmar ADK 2.x em adk.dev (via `llms.txt`), fixar versão em `pyproject.toml`
- `comum/`: `config.py` (.env), `modelo.py` (fábrica: Gemini/DeepSeek/Claude via LiteLLM +
  modelo simulado), `metricas.py` (latência, tokens, custo, taxa de falha), `tracing.py`
  (OpenTelemetry local/console), `evals.py` (rodar `evals.json`, comparar versões)
- `projetos/_modelo/`: projeto.yaml, README.md, agent.py, evals.json, test_agent.py
- `scripts/`: `gerar_indice.py` (índice + tabelas a partir dos `projeto.yaml`),
  `validar.py` (estrutura, limites de palavras/linhas, links internos), `gerar_pdf.py` (esqueleto)
- `pyproject.toml`, `.env.example`, `.gitignore`, `LICENSE` (MIT); ruff + pytest
- Pronto: `pytest` verde sem chave; `validar.py` sem erro

## Fase 2 — Piloto `[x]` (revisão do usuário pulada a pedido; ainda é o padrão)
- `.claude/skills/study-guide/SKILL.md` (ciclo Situar→Estudar→Perguntar→Avaliar→
  Implementar/medir→Registrar; modos `guiado`/`rápido`; "não sei" = dica→exemplo→resposta)
- `projetos/01-assistente-faq` completo: versão simples, medição, versão melhorada,
  comparação, 3–5 decisões, desafio para PR, `DECISOES.md` de exemplo

## Fase 3 — Conceitos `[x]` (22 arquivos)
Formato: o que é, analogia, Mermaid, quando usar, quando NÃO usar, como medir, erro comum, links.
- 3a Fundamentos: mcp, loop-do-agente, multiagentes, agent-harness, ai-gateway, guardrails,
  custo-inferencia, evals, observabilidade, engenharia-de-contexto, humano-no-loop, a2a
- 3b Conhecimento: rag-basico, rag-hibrido, rag-reranking, rag-agentico, graphrag, cag, kag,
  jev (conferir doc oficial), memoria, text-to-sql

## Fase 4 — Guias de decisão `[x]`
um-ou-varios-agentes, camada-de-conhecimento, qual-rag, workflow-ou-autonomo,
tool-mcp-ou-agente

## Fases 5–11 — Projetos (lotes de 3) `[x]`
- 5: 02 pesquisador · 03 organizador (consome MCP) · 04 API como MCP
- 6: 05 avaliador · 06 manual (CAG) · 07 busca (RAG básico)
- 7: 08 suporte (híbrido+rerank) · 09 Jev+RAG · 10 normas (KAG/GraphRAG)
- 8: 11 vendas (text-to-SQL) · 12 roteador · 13 tutor (memória)
- 9: 14 linha editorial · 15 um contra vários · 16 equipe de pesquisa
- 10: 17 triagem (A2A) · 18 atendimento seguro · 19 central de modelos
- 11: 20 sistema completo (justifica o que NÃO usou)

## Fase 12 — Comunidade `[x]`
README (tabela gerada), CONTRIBUTING (5 passos), template de PR, 3 templates de issue,
CI (`.github/workflows/ci.yml`: ruff, pytest simulado, validar.py, índice atualizado).

## Fase 13 — PDF e revisão final `[x]`
`scripts/gerar_pdf.py` → `guia-completo.pdf` (105 páginas, 27 diagramas). Conferidas: capa,
sumário, conceito com diagrama, guia com árvore e tabela, fim de projeto com lista.

## Decisões tomadas
- ADK fixado em `google-adk[a2a,mcp]==2.17.1`; API conferida no código instalado e em adk.dev.
- PDF: Markdown → HTML (python-markdown) → Chrome headless; Mermaid → PNG com `mmdc` usando o
  mesmo Chrome (sem baixar Chromium). WeasyPrint descartado (não renderiza Mermaid).
- Busca: índice em memória, Python puro (`comum/recuperacao.py`); embeddings `hash` por padrão,
  `sentence-transformers` opcional. Chroma/LanceDB citados como troca, não implementados.
- Multi-provedor: `LiteLlm` do ADK para `provedor/modelo`; Gemini por string nativa.
- Jev: interface oficial de classificadores do ADK (`labs.classifiers`); `TypesafeClassifier`
  se houver `TYPESAFE_API_KEY`, senão `ClassificadorLocal`.

## Pendências (dependem do usuário ou de recursos externos)
- Métricas com modelo real: todas as células "a medir" (precisa de `.env` com chave).
- Jev real, `sentence-transformers` e servidor MCP oficial de arquivos: não executados aqui.
- CI só roda quando houver remoto no GitHub; nada foi commitado nem publicado.
