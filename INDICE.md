# Índice

> Gerado por `scripts/gerar_indice.py`. Não edite à mão.

## Projetos
| # | Projeto | Ensina | Nível |
|---|---|---|---|
| 01 | [Assistente de FAQ](projetos/01-assistente-faq/README.md) | agente único, linha de base, tracing | iniciante |
| 02 | [Pesquisador com ferramentas](projetos/02-pesquisador-ferramentas/README.md) | loop do agente, limite de passos | iniciante |
| 03 | [Organizador de arquivos](projetos/03-organizador-arquivos/README.md) | consumir um servidor MCP | iniciante |
| 04 | [API própria como MCP](projetos/04-api-como-mcp/README.md) | criar um servidor MCP | intermediário |
| 05 | [Avaliador de respostas](projetos/05-avaliador-respostas/README.md) | evals, juiz LLM e seus vieses | intermediário |
| 06 | [Manual de produto](projetos/06-manual-produto/README.md) | CAG e cache de contexto | intermediário |
| 07 | [Busca em documentos](projetos/07-busca-documentos/README.md) | RAG básico, chunking, recall | intermediário |
| 08 | [Suporte técnico](projetos/08-suporte-tecnico/README.md) | RAG híbrido e reranking | intermediário |
| 09 | [Não está nos documentos](projetos/09-nao-esta-nos-documentos/README.md) | Jev + RAG, saber não responder | avançado |
| 10 | [Consulta a normas](projetos/10-consulta-normas/README.md) | KAG e GraphRAG | avançado |
| 11 | [Analista de vendas](projetos/11-analista-vendas/README.md) | text-to-SQL: quando RAG é a escolha errada | intermediário |
| 12 | [Roteador de conhecimento](projetos/12-roteador-conhecimento/README.md) | RAG agêntico: escolher entre SQL, RAG, CAG, KAG | avançado |
| 13 | [Tutor pessoal](projetos/13-tutor-pessoal/README.md) | memória, sessão e estado | intermediário |
| 14 | [Linha editorial](projetos/14-linha-editorial/README.md) | workflow sequencial, paralelo e em loop | intermediário |
| 15 | [Um contra vários](projetos/15-um-contra-varios/README.md) | mesma tarefa em 1 e N agentes, com medição | avançado |
| 16 | [Equipe de pesquisa](projetos/16-equipe-pesquisa/README.md) | coordenador, contexto próprio, síntese | avançado |
| 17 | [Triagem de chamados](projetos/17-triagem-chamados/README.md) | multiagente simétrico x assimétrico, A2A | avançado |
| 18 | [Atendimento seguro](projetos/18-atendimento-seguro/README.md) | guardrails, injeção de prompt, humano no loop | avançado |
| 19 | [Central de modelos](projetos/19-central-modelos/README.md) | AI gateway, roteamento e custo | avançado |
| 20 | [Sistema completo](projetos/20-sistema-completo/README.md) | harness, observabilidade e todas as decisões | avançado |

## Conceitos
- [A2A (Agent2Agent)](conceitos/a2a.md): A2A é um protocolo aberto para **agentes conversarem com agentes** que rodam em outros serviços, feitos por outros times ou outros frameworks.
- [Agent harness](conceitos/agent-harness.md): O harness é tudo o que fica em volta do modelo e transforma um LLM em um sistema confiável: **plano** (o que fazer e em que ordem), **memória** (o que lembrar entre turnos e sessões), **tools** (o que pode fazer), **estado** (onde está na tarefa), **regras** (guardrails, limites, permissões) e **evals** (como saber se está funcionando).
- [AI gateway](conceitos/ai-gateway.md): Um AI gateway é uma camada entre seus agentes e os provedores de modelo.
- [CAG (Cache-Augmented Generation)](conceitos/cag.md): CAG é colocar **todo o conhecimento necessário no contexto** do modelo, de uma vez, e reaproveitar esse contexto entre as perguntas com **cache de prompt** ou **cache de contexto**.
- [Custo de inferência](conceitos/custo-inferencia.md): Custo de inferência é o que você paga para o modelo processar cada pedido.
- [Engenharia de contexto](conceitos/engenharia-de-contexto.md): Engenharia de contexto é decidir **o que entra na janela do modelo a cada chamada**: instrução, exemplos, descrições de tools, histórico, memória, documentos recuperados, estado.
- [Evals](conceitos/evals.md): Evals são testes para sistemas não determinísticos.
- [GraphRAG](conceitos/graphrag.md): GraphRAG constrói um **grafo de conhecimento** a partir dos documentos (entidades como nós, relações como arestas) e usa o grafo na hora de responder.
- [Guardrails de entrada e saída](conceitos/guardrails.md): Guardrails são verificações que rodam **antes** do modelo (entrada) e **depois** dele (saída).
- [Humano no loop](conceitos/humano-no-loop.md): Humano no loop é um ponto do fluxo em que o agente **para e espera** uma pessoa: aprovar uma ação, escolher entre opções, corrigir um dado ou assumir o atendimento.
- [Jev (modelo de decisão)](conceitos/jev.md): Jev é um **modelo de decisão** da TypeSafe AI.
- [KAG (Knowledge Augmented Generation)](conceitos/kag.md): KAG combina um **grafo de conhecimento** com **raciocínio lógico** guiado.
- [Loop do agente](conceitos/loop-do-agente.md): Um agente é um LLM dentro de um laço: ele **planeja** o próximo passo, **age** chamando uma tool, **observa** o resultado e **reavalia** se já pode responder.
- [MCP (Model Context Protocol)](conceitos/mcp.md): MCP é um protocolo aberto que padroniza como uma aplicação de IA descobre e usa **tools**, **recursos** (dados para leitura) e **prompts** oferecidos por um servidor.
- [Memória](conceitos/memoria.md): Memória é o que o agente lembra além da mensagem atual.
- [Sistemas multiagentes](conceitos/multiagentes.md): Um sistema multiagente divide o trabalho entre vários agentes, cada um com instrução, tools e contexto próprios.
- [Observabilidade](conceitos/observabilidade.md): Observabilidade é conseguir responder "o que o agente fez e por quê" depois que ele fez.
- [RAG agêntico](conceitos/rag-agentico.md): No RAG agêntico, o agente **decide como buscar**: se precisa buscar, em qual fonte (documentos, banco SQL, grafo, cache de contexto), com qual consulta, e se o resultado basta ou precisa de outra busca.
- [RAG básico](conceitos/rag-basico.md): RAG (Retrieval-Augmented Generation) é buscar trechos relevantes nos seus documentos e colocá-los no prompt antes de o modelo responder.
- [RAG híbrido](conceitos/rag-hibrido.md): RAG híbrido combina duas buscas e funde os resultados: - **Lexical** (BM25): acha palavras exatas.
- [RAG com reranking](conceitos/rag-reranking.md): Reranking é uma segunda etapa de ordenação.
- [Text-to-SQL](conceitos/text-to-sql.md): Text-to-SQL é o agente traduzir uma pergunta em linguagem natural para uma consulta SQL, executá-la no banco e responder com o resultado.

## Guias de decisão
- [Que camada de conhecimento?](decisoes/camada-de-conhecimento.md): flowchart TB
- [Qual RAG?](decisoes/qual-rag.md): flowchart TB
- [Tool simples, MCP ou outro agente?](decisoes/tool-mcp-ou-agente.md): Três formas de dar uma capacidade nova ao agente:
- [Um agente ou vários?](decisoes/um-ou-varios-agentes.md): flowchart TB
- [Workflow fixo ou agente autônomo?](decisoes/workflow-ou-autonomo.md): Um **workflow** tem passos definidos em código (no ADK 2.x, um `Workflow` em grafo com nós e

## Onde cada conceito aparece
| conceito ou decisão | projetos |
|---|---|
| a2a | 17 |
| agent-harness | 18, 20 |
| ai-gateway | 19, 20 |
| cag | 06, 12 |
| camada-de-conhecimento | 01, 06, 07, 10, 11, 12, 20 |
| custo-inferencia | 01, 02, 05, 06, 12, 15, 19 |
| engenharia-de-contexto | 01, 03, 06, 13, 16 |
| evals | 01, 05, 07, 14, 15, 20 |
| graphrag | 10 |
| guardrails | 03, 09, 11, 18, 20 |
| humano-no-loop | 18, 20 |
| jev | 09, 12 |
| kag | 10, 12 |
| loop-do-agente | 01, 02, 14, 16 |
| mcp | 03, 04 |
| memoria | 13 |
| multiagentes | 14, 15, 16, 17 |
| observabilidade | 01, 02, 04, 17, 19, 20 |
| qual-rag | 07, 08, 09, 10, 20 |
| rag-agentico | 10, 12, 20 |
| rag-basico | 07, 08, 09, 11 |
| rag-hibrido | 08, 10 |
| rag-reranking | 08, 09 |
| text-to-sql | 11, 12 |
| tool-mcp-ou-agente | 03, 04, 12, 17, 20 |
| um-ou-varios-agentes | 01, 15, 16, 17, 20 |
| workflow-ou-autonomo | 02, 14, 16, 18, 20 |
