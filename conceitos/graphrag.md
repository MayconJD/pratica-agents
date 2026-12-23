# GraphRAG

## O que é
GraphRAG constrói um **grafo de conhecimento** a partir dos documentos (entidades como nós,
relações como arestas) e usa o grafo na hora de responder. Há dois usos principais:
- **Busca local**: partir das entidades da pergunta e seguir as relações vizinhas
  ("quais normas citam a NR-10?").
- **Busca global**: agrupar o grafo em comunidades e resumir cada uma, para responder perguntas
  sobre o conjunto inteiro ("quais são os grandes temas destas normas?").

A extração de entidades e relações costuma ser feita por um LLM na indexação, o que é caro.

## Analogia
Um quadro de investigação na parede, com fotos ligadas por barbantes. Ler os depoimentos um a um
(RAG) não mostra que duas pessoas se conhecem por um terceiro; o quadro mostra.

## Diagrama
```mermaid
flowchart LR
  D[Documentos] --> X[Extração de<br/>entidades e relações]
  X --> G[(Grafo)]
  G --> CM[Comunidades<br/>e resumos]
  Q[Pergunta] --> E[Entidades da pergunta]
  E --> G
  G --> V[Vizinhança + trechos]
  CM --> V
  V --> M((LLM))
```

## Quando usar
- As perguntas dependem de **relações** entre documentos: citações, hierarquias, dependências.
- Perguntas globais, que nenhum trecho isolado responde.
- O corpus é estável o bastante para justificar o custo de indexação.

## Quando NÃO usar
- Perguntas factuais simples, respondidas por um trecho: RAG básico ou híbrido basta.
- Documentos que mudam todo dia: reconstruir o grafo custa caro.
- Se as relações já existem estruturadas (banco relacional, planilha): consulte-as direto.

## Como medir
- Separe nos evals as perguntas de **vários saltos** e as **globais**; compare GraphRAG com RAG
  híbrido nelas e nas perguntas simples (onde o grafo não deveria piorar).
- **Custo de indexação** (tokens gastos na extração) e tempo de reconstrução.
- **Qualidade do grafo**: numa amostra, as relações extraídas estão certas? Erro na extração
  vira resposta errada com aparência de rigor.

## Erro comum
Adotar GraphRAG porque "grafos são mais inteligentes", sem ter perguntas de relação no eval.
Outro erro é não revisar a extração: um LLM que inventa uma relação contamina todas as respostas
que passam por ela.

## Links oficiais
- Microsoft GraphRAG: https://microsoft.github.io/graphrag/
- Artigo "From Local to Global" (GraphRAG): https://arxiv.org/abs/2404.16130
- Veja também [KAG](kag.md), que adiciona raciocínio lógico sobre o grafo.
