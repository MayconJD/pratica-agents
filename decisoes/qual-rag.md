# Qual RAG?

> Parta do [básico](../conceitos/rag-basico.md) e suba **um nível por vez**, só quando a métrica
> mostrar o gargalo. Projetos: 07, 08, 09, 10, 12.

## Árvore de decisão
```mermaid
flowchart TB
  A[RAG básico + eval de busca] --> B{"recall@k grande<br/>é baixo?"}
  B -- sim --> C{Falha em termos exatos<br/>códigos, siglas?}
  C -- sim --> H[RAG híbrido BM25 + vetorial]
  C -- não --> CH[Revise chunking e embeddings]
  B -- não --> D{"recall@k pequeno baixo,<br/>mas o certo está no top-50?"}
  D -- sim --> RR[Reranking]
  D -- não --> E{Responde sem evidência<br/>quando não há resposta?}
  E -- sim --> J[Gate de evidência:<br/>Jev ou reranker + limiar]
  E -- não --> F{Perguntas de vários saltos<br/>ou várias fontes?}
  F -- sim --> AG[RAG agêntico]
  F -- não --> G{Relações e regras<br/>entre documentos?}
  G -- sim --> GR[GraphRAG / KAG]
  G -- não --> OK[Fique onde está]
```

## Cenários
| Sintoma medido | Gargalo | Próximo nível |
|---|---|---|
| recall@20 baixo em perguntas com código de erro | busca lexical ausente | [híbrido](../conceitos/rag-hibrido.md) |
| recall@20 alto, recall@3 baixo | ordem | [reranking](../conceitos/rag-reranking.md) |
| responde perguntas fora do acervo | falta de gate | [Jev](../conceitos/jev.md) ou reranker com limiar |
| "fornecedor do produto mais vendido" | vários saltos | [agêntico](../conceitos/rag-agentico.md) |
| "quais normas são afetadas pela revisão da X?" | relações | [GraphRAG](../conceitos/graphrag.md) / [KAG](../conceitos/kag.md) |

## Critérios mensuráveis
| Métrica | Onde | Ferramenta |
|---|---|---|
| recall@k e MRR | busca | `comum.recuperacao.avaliar_busca` |
| acerto e recusa correta | resposta | `python -m comum.evals projetos/<NN>` |
| latência p95 | por nível | coluna `latencia_p95_s` |
| custo por pergunta certa | por nível | tokens e preço do `.env` |

**Ponto de partida** (não é regra universal): suba de nível quando o ganho esperado no gargalo
for de pelo menos 10 pontos percentuais em recall ou MRR no seu conjunto, e confirme que o
acerto final também subiu. Se a busca melhorou e a resposta não, o gargalo mudou de lugar.

## Perguntas para o `/study-guide`
- Qual o recall@5 e o recall@20 da sua linha de base? O que a diferença entre os dois diz?
- Nos casos que falham, o trecho certo existe no acervo?
- Quanto de latência extra seu usuário aceita por um ponto de acerto?
