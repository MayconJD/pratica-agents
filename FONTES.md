# Fontes para estudar

> Gerado por `scripts/gerar_indice.py` a partir de `fontes.yaml` e da seção "Links oficiais" de
> cada conceito. Não edite à mão. Links conferidos com `python scripts/verificar_fontes.py`.
> Quase tudo está em inglês; no YouTube, ative as legendas com tradução automática.

## Vídeos, cursos e leituras por tema

### Fundamentos de LLMs

| tipo | título | autor | idioma |
|---|---|---|---|
| vídeo | [[1hr Talk] Intro to Large Language Models](https://www.youtube.com/watch?v=zjkBMFhNj_g) | Andrej Karpathy | en |
| vídeo | [Deep Dive into LLMs like ChatGPT](https://www.youtube.com/watch?v=7xTGNNLPyMI) | Andrej Karpathy | en |

### Agentes, loop e multiagentes
Conceitos: [Loop do agente](conceitos/loop-do-agente.md), [Agent harness](conceitos/agent-harness.md), [Sistemas multiagentes](conceitos/multiagentes.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| vídeo | [How We Build Effective Agents: Barry Zhang, Anthropic](https://www.youtube.com/watch?v=D7_ipDqhtwk) | AI Engineer | en |
| texto | [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | Anthropic | en |
| texto | [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Anthropic | en |

### Google ADK

> Vídeos de 2025, gravados antes do ADK 2.x. Os conceitos valem; a API mudou (Workflow em grafo). Confira sempre em https://adk.dev.

| tipo | título | autor | idioma |
|---|---|---|---|
| vídeo | [Introducing Agent Development Kit](https://www.youtube.com/watch?v=zgrOwow_uTQ) | Google for Developers | en |
| vídeo | [Getting started with Agent Development Kit](https://www.youtube.com/watch?v=44C8u0CDtSo) | Google for Developers | en |
| curso | [ADK Crash Course - From Beginner To Expert](https://codelabs.developers.google.com/onramp/instructions) | Google Codelabs | en |
| código | [google/adk-recipes](https://github.com/google/adk-recipes) | Google | en |

### MCP
Conceitos: [MCP (Model Context Protocol)](conceitos/mcp.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| vídeo | [Building Agents with Model Context Protocol - Full Workshop with Mahesh Murag of Anthropic](https://www.youtube.com/watch?v=kQmXtrmQ5Zg) | AI Engineer | en |
| curso | [MCP: Build Rich-Context AI Apps with Anthropic](https://www.deeplearning.ai/short-courses/mcp-build-rich-context-ai-apps-with-anthropic/) | DeepLearning.AI | en |

### A2A
Conceitos: [A2A (Agent2Agent)](conceitos/a2a.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| curso | [A2A: The Agent2Agent Protocol](https://learn.deeplearning.ai/courses/a2a-the-agent2agent-protocol/information) | DeepLearning.AI | en |

### RAG
Conceitos: [RAG básico](conceitos/rag-basico.md), [RAG híbrido](conceitos/rag-hibrido.md), [RAG com reranking](conceitos/rag-reranking.md), [RAG agêntico](conceitos/rag-agentico.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| vídeo | [RAG From Scratch (playlist)](https://www.youtube.com/playlist?list=PLfaIDFEXuae2LXbO1_PKyVJiQ23ZztA0x) | LangChain | en |
| vídeo | [Learn RAG From Scratch – Python AI Tutorial from a LangChain Engineer](https://www.youtube.com/watch?v=sVcwVQRHIc8) | freeCodeCamp.org | en |
| código | [langchain-ai/rag-from-scratch](https://github.com/langchain-ai/rag-from-scratch) | LangChain | en |

### Engenharia de contexto
Conceitos: [Engenharia de contexto](conceitos/engenharia-de-contexto.md), [Memória](conceitos/memoria.md), [CAG (Cache-Augmented Generation)](conceitos/cag.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| texto | [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Anthropic | en |
| podcast | [Context Engineering for Agents - Lance Martin, LangChain](https://www.latent.space/p/context-engineering-for-agents-lance) | Latent Space | en |

### Evals
Conceitos: [Evals](conceitos/evals.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| texto | [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) | Hamel Husain | en |
| texto | [Using LLM-as-a-Judge For Evaluation: A Complete Guide](https://hamel.dev/blog/posts/llm-judge/) | Hamel Husain | en |
| curso | [Evaluating AI Agents](https://www.deeplearning.ai/short-courses/evaluating-ai-agents/) | DeepLearning.AI | en |

### Segurança e injeção de prompt
Conceitos: [Guardrails de entrada e saída](conceitos/guardrails.md), [Humano no loop](conceitos/humano-no-loop.md)

| tipo | título | autor | idioma |
|---|---|---|---|
| vídeo | [Prompt Injection, explained](https://www.youtube.com/watch?v=FgxwCaL6UTA) | Simon Willison | en |
| vídeo | [A RMC: Simon Willison on Industry's Tardy Response to the AI Prompt Injection Vulnerability](https://www.youtube.com/watch?v=tWp77I-L2KY) | RedMonk | en |
| texto | [Simon Willison: Prompt injection (série de artigos)](https://simonwillison.net/series/prompt-injection/) | Simon Willison | en |

## Links oficiais de cada conceito

### [A2A (Agent2Agent)](conceitos/a2a.md)
- Protocolo A2A: <https://a2a-protocol.org/>
- ADK, introdução ao A2A: <https://adk.dev/a2a/intro/>
- ADK, expor um agente: <https://adk.dev/a2a/quickstart-exposing/>
- ADK, consumir um agente: <https://adk.dev/a2a/quickstart-consuming/>

### [Agent harness](conceitos/agent-harness.md)
- ADK, callbacks: <https://adk.dev/callbacks/>
- ADK, plugins: <https://adk.dev/plugins/>
- ADK, sessões e estado: <https://adk.dev/sessions/>
- Anthropic, construindo agentes eficazes: <https://www.anthropic.com/engineering/building-effective-agents>

### [AI gateway](conceitos/ai-gateway.md)
- ADK, roteamento de modelos: <https://adk.dev/agents/models/routing/>
- ADK, fallback de modelos: <https://adk.dev/agents/models/fallback/>
- ADK, LiteLLM: <https://adk.dev/agents/models/litellm/>
- LiteLLM Proxy: <https://docs.litellm.ai/docs/simple_proxy>

### [CAG (Cache-Augmented Generation)](conceitos/cag.md)
- ADK, cache de contexto: <https://adk.dev/context/caching/>
- Artigo "Don't Do RAG: When Cache-Augmented Generation is All You Need": <https://arxiv.org/abs/2412.15605>
- Gemini API, cache de contexto: <https://ai.google.dev/gemini-api/docs/caching>

### [Custo de inferência](conceitos/custo-inferencia.md)
- ADK, cache de contexto: <https://adk.dev/context/caching/>
- ADK, compactação de contexto: <https://adk.dev/context/compaction/>
- Gemini API, preços: <https://ai.google.dev/gemini-api/docs/pricing>

### [Engenharia de contexto](conceitos/engenharia-de-contexto.md)
- ADK, contexto: <https://adk.dev/context/>
- ADK, compactação: <https://adk.dev/context/compaction/>
- Anthropic, engenharia de contexto para agentes: <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>

### [Evals](conceitos/evals.md)
- ADK, avaliação: <https://adk.dev/evaluate/>
- ADK, critérios de avaliação: <https://adk.dev/evaluate/criteria/>
- Judging LLM-as-a-Judge (vieses do juiz): <https://arxiv.org/abs/2306.05685>

### [GraphRAG](conceitos/graphrag.md)
- Microsoft GraphRAG: <https://microsoft.github.io/graphrag/>
- Artigo "From Local to Global" (GraphRAG): <https://arxiv.org/abs/2404.16130>
- Veja também [KAG](conceitos/kag.md), que adiciona raciocínio lógico sobre o grafo.

### [Guardrails de entrada e saída](conceitos/guardrails.md)
- ADK, segurança: <https://adk.dev/safety/>
- ADK, callbacks: <https://adk.dev/callbacks/types-of-callbacks/>
- OWASP Top 10 para aplicações com LLM: <https://genai.owasp.org/llm-top-10/>

### [Humano no loop](conceitos/humano-no-loop.md)
- ADK, confirmação de tools: <https://adk.dev/tools-custom/confirmation/>
- ADK, entrada humana em workflows: <https://adk.dev/graphs/human-input/>
- ADK, escolha do usuário: <https://adk.dev/human-input/user-choice/>

### [Jev (modelo de decisão)](conceitos/jev.md)
- ADK, classificador TypeSafe Jev: <https://adk.dev/agents/models/classifiers/typesafe-jev/>
- ADK, classificadores: <https://adk.dev/agents/models/classifiers/>
- TypeSafe: <https://typesafe.ai>

### [KAG (Knowledge Augmented Generation)](conceitos/kag.md)
- KAG (OpenSPG): <https://github.com/OpenSPG/KAG>
- Artigo do KAG: <https://arxiv.org/abs/2409.13731>
- Veja também [GraphRAG](conceitos/graphrag.md) e [RAG agêntico](conceitos/rag-agentico.md).

### [Loop do agente](conceitos/loop-do-agente.md)
- ADK, agentes LLM: <https://adk.dev/agents/llm-agents/>
- ADK, function tools: <https://adk.dev/tools-custom/function-tools/>
- ReAct (artigo que popularizou o padrão): <https://arxiv.org/abs/2210.03629>

### [MCP (Model Context Protocol)](conceitos/mcp.md)
- Especificação e guias: <https://modelcontextprotocol.io/>
- ADK, MCP tools: <https://adk.dev/tools-custom/mcp-tools/>
- ADK, agente como servidor MCP: <https://adk.dev/tools-custom/mcp-tools/agent-as-server/>

### [Memória](conceitos/memoria.md)
- ADK, sessões, estado e memória: <https://adk.dev/sessions/>
- ADK, estado: <https://adk.dev/sessions/state/>
- ADK, memória: <https://adk.dev/sessions/memory/>

### [Sistemas multiagentes](conceitos/multiagentes.md)
- ADK, agentes e workflows: <https://adk.dev/agents/>
- ADK, workflows em grafo: <https://adk.dev/graphs/>
- Anthropic, sistema multiagente de pesquisa: <https://www.anthropic.com/engineering/multi-agent-research-system>
- Anthropic, construindo agentes eficazes: <https://www.anthropic.com/engineering/building-effective-agents>

### [Observabilidade](conceitos/observabilidade.md)
- ADK, observabilidade: <https://adk.dev/observability/>
- ADK, traces: <https://adk.dev/observability/traces/>
- OpenTelemetry, convenções para GenAI: <https://opentelemetry.io/docs/specs/semconv/gen-ai/>

### [RAG agêntico](conceitos/rag-agentico.md)
- ADK, rotas em workflows: <https://adk.dev/graphs/routes/>
- ADK, roteamento de agentes: <https://adk.dev/agents/routing/>
- Anthropic, construindo agentes eficazes: <https://www.anthropic.com/engineering/building-effective-agents>

### [RAG básico](conceitos/rag-basico.md)
- Artigo original do RAG: <https://arxiv.org/abs/2005.11401>
- ADK, recuperação de arquivos: <https://adk.dev/integrations/filesretrieval/>
- ADK, grounding: <https://adk.dev/grounding/>

### [RAG híbrido](conceitos/rag-hibrido.md)
- BM25 (Robertson e Zaragoza, fundamentos): <https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf>
- Reciprocal Rank Fusion (Cormack et al.): <https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf>
- ADK, recuperação de arquivos: <https://adk.dev/integrations/filesretrieval/>

### [RAG com reranking](conceitos/rag-reranking.md)
- Sentence Transformers, cross-encoders: <https://www.sbert.net/docs/cross_encoder/usage/usage.html>
- ADK, classificadores (Jev e outros): <https://adk.dev/agents/models/classifiers/>
- Artigo "Passage Re-ranking with BERT": <https://arxiv.org/abs/1901.04085>

### [Text-to-SQL](conceitos/text-to-sql.md)
- ADK, MCP Toolbox para bancos de dados: <https://adk.dev/integrations/mcp-toolbox-for-databases/>
- Spider (benchmark de text-to-SQL): <https://yale-lily.github.io/spider>
- SQLite, consultas: <https://www.sqlite.org/lang_select.html>
