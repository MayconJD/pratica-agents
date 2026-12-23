# estudos-llm: arquitetura de agentes de IA na prática

20 projetos em **Google ADK 2.x** (Python) e uma skill, `/study-guide`, que orienta você
**durante** a construção. Em cada decisão de arquitetura, a skill para, indica o que estudar, faz
uma pergunta sobre o seu cenário, avalia a resposta com dados e só então implementa e mede.

A tese: **medir antes de adicionar complexidade**. Cada projeto tem uma versão simples, uma forma
de medir, uma versão melhorada e uma seção "quando NÃO usar". Às vezes a medição mostra que a
melhoria não melhora nada ([projeto 08](projetos/08-suporte-tecnico/README.md)), e isso também é resultado.

## Começar
```bash
git clone <este repositório> && cd estudos-llm
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                                               # tudo roda sem chave, com modelo simulado
python -m comum.evals projetos/01-assistente-faq     # compara as versões do projeto 01
```
Com modelo real, copie `.env.example` para `.env` e defina `MODELO` (Gemini, DeepSeek, Claude,
via LiteLLM) e a chave do provedor. Nenhuma chave fica no código.

No Claude Code, dentro da pasta: `/study-guide 01` (modo `guiado`) ou `/study-guide 07 rápido`.

## Projetos
<!-- indice:inicio -->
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
<!-- indice:fim -->

Conceitos, guias de decisão e onde cada conceito aparece: [INDICE.md](INDICE.md).
Vídeos, cursos, leituras e links oficiais para estudar, por tema: [FONTES.md](FONTES.md).

## Como o repositório está organizado
| pasta | conteúdo |
|---|---|
| [conceitos/](conceitos/) | um arquivo por conceito: o que é, quando usar, quando NÃO usar, como medir |
| [decisoes/](decisoes/) | guias "quando usar o quê", com árvore, cenários e critérios |
| [comum/](comum/) | modelo (real ou simulado), execução, métricas, tracing, evals, recuperação, classificador, gateway |
| [projetos/](projetos/) | os 20 projetos e o [modelo](projetos/_modelo/) para criar o seu |
| [scripts/](scripts/) | índice, validação e PDF, todos gerados por script |

## Sobre os números
Os testes usam um **modelo simulado** determinístico, para o CI rodar sem chave e sem custo. Ele
prova que o pipeline, as defesas e a arquitetura funcionam; não mede a qualidade de um modelo real.
Por isso os READMEs separam três tipos de número:
- **medido**: não depende de LLM (recall de busca, curva de limiar, chamadas por arquitetura);
- **simulado**: vem do modelo simulado e está marcado assim;
- **a medir**: depende de modelo real, e o comando para medir está ao lado.

## Guia em PDF
`python scripts/gerar_pdf.py` gera `guia-completo.pdf` com capa, sumário, conceitos, decisões e projetos.

## Contribuir
Veja [CONTRIBUTING.md](CONTRIBUTING.md): um projeto novo em 5 passos, a partir de `projetos/_modelo/`.

Licença [MIT](LICENSE).
