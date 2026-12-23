# RAG agêntico

## O que é
No RAG agêntico, o agente **decide como buscar**: se precisa buscar, em qual fonte (documentos,
banco SQL, grafo, cache de contexto), com qual consulta, e se o resultado basta ou precisa de outra
busca. A recuperação vira uma ou mais **tools** dentro do [loop do agente](loop-do-agente.md), em vez
de um passo fixo antes do modelo.

Dois padrões principais: **roteamento** (escolher a fonte certa para cada pergunta) e
**múltiplos saltos** (buscar, ler, formular a próxima busca com o que aprendeu). No ADK 2.x, o
roteamento pode ser uma rota do `Workflow`, decidida por um LLM ou por um classificador.

## Analogia
Um bibliotecário em vez de um catálogo. O catálogo devolve o que você pediu; o bibliotecário
pergunta o que você quer saber, vai à seção certa e volta se o primeiro livro não respondeu.

## Diagrama
```mermaid
flowchart TB
  Q[Pergunta] --> A{Agente decide}
  A -- números, filtros --> S[(SQL)]
  A -- texto livre --> R[RAG]
  A -- relações --> G[Grafo / KAG]
  A -- manual curto --> C[CAG]
  S --> V{Basta?}
  R --> V
  G --> V
  C --> V
  V -- não --> A
  V -- sim --> F[Resposta]
```

## Quando usar
- Há fontes diferentes, cada uma boa para um tipo de pergunta.
- Perguntas de **vários saltos**: "qual o fornecedor do produto mais vendido em março?"
- O RAG fixo erra porque a pergunta original não é uma boa consulta de busca.

## Quando NÃO usar
- Uma fonte só, perguntas diretas: RAG fixo é mais barato, rápido e previsível.
- Latência apertada: cada decisão e cada salto é uma chamada a mais ao modelo.
- Sem evals por tipo de pergunta: você não saberá se o roteamento acerta.

## Como medir
- **Acerto de rota**: em cada caso do eval, anote a fonte certa e verifique a tool chamada
  (critério `tools`).
- **Saltos por pergunta** e custo correspondente.
- **Acerto final** contra a versão com rota fixa, por tipo de pergunta.
- Compare o roteador por LLM com um roteador por regras ou classificador: muitas vezes empatam
  em acerto e o classificador é bem mais barato.

## Erro comum
Dar ao agente cinco fontes "para ele escolher" sem descrever bem quando usar cada uma. A
descrição da tool é o critério de roteamento: precisa dizer para que serve e para que **não**
serve. Outro erro: não limitar os saltos.

## Links oficiais
- ADK, rotas em workflows: https://adk.dev/graphs/routes/
- ADK, roteamento de agentes: https://adk.dev/agents/routing/
- Anthropic, construindo agentes eficazes: https://www.anthropic.com/engineering/building-effective-agents
