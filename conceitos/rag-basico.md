# RAG básico

## O que é
RAG (Retrieval-Augmented Generation) é buscar trechos relevantes nos seus documentos e
colocá-los no prompt antes de o modelo responder. O pipeline básico tem duas fases:
- **Indexação** (uma vez): dividir os documentos em trechos (*chunking*), gerar um embedding de
  cada trecho e guardar num índice vetorial.
- **Consulta** (a cada pergunta): gerar o embedding da pergunta, buscar os *k* trechos mais
  parecidos e pedir ao modelo que responda **só** com base neles, citando a fonte.

Em `comum/recuperacao.py` estão `fatiar`, `fatiar_por_secao`, `IndiceVetorial` e as métricas
`recall_em_k` e `mrr`.

## Analogia
Uma prova com consulta: o aluno não decora o livro inteiro, procura o capítulo certo e responde
com base nele. Se procurar no capítulo errado, responde errado com toda a confiança.

## Diagrama
```mermaid
flowchart LR
  D[Documentos] --> CH[Chunking] --> E[Embeddings] --> I[(Índice)]
  Q[Pergunta] --> EQ[Embedding] --> B[Busca top-k]
  I --> B
  B --> P[Prompt: pergunta + trechos]
  P --> M((LLM)) --> R[Resposta com fonte]
```

## Quando usar
- O conhecimento não cabe no prompt, ou cabe mas custa caro repetir em toda chamada.
- Os documentos mudam com frequência e você não quer re-treinar nada.
- Você precisa citar a fonte da resposta.

## Quando NÃO usar
- Poucos documentos que cabem com folga no contexto: [CAG](cag.md) é mais simples.
- Dados tabulares com perguntas de soma, média e filtro: use [text-to-SQL](text-to-sql.md).
- Perguntas que dependem de relações entre muitas entidades: veja [GraphRAG](graphrag.md) e [KAG](kag.md).

## Como medir
Meça a **busca** separada da **resposta**. Para a busca, monte pares pergunta → trecho relevante e
calcule **recall@k** (o trecho certo veio entre os k primeiros?) e **MRR** (em que posição veio).
Para a resposta, use os critérios do `evals.json` e verifique se a fonte citada é a certa. Se o
recall é baixo, nenhum prompt conserta a resposta.

## Erro comum
Ajustar o prompt quando o problema é a busca. Primeiro confira o recall. Depois, o tamanho do
trecho: pequeno demais perde contexto, grande demais dilui o embedding. Tamanhos como 200 a 500
tokens com sobreposição são um **ponto de partida**, não regra; meça com seus documentos. Outro
erro é esquecer de reindexar quando o documento muda.

## Links oficiais
- Artigo original do RAG: https://arxiv.org/abs/2005.11401
- ADK, recuperação de arquivos: https://adk.dev/integrations/filesretrieval/
- ADK, grounding: https://adk.dev/grounding/
