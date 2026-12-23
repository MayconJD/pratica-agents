# RAG com reranking

## O que é
Reranking é uma segunda etapa de ordenação. A primeira busca (vetorial, lexical ou híbrida) é
rápida e traz muitos candidatos, por exemplo 20 a 50. O **reranker** olha cada par
(pergunta, trecho) com mais atenção e reordena, para que só os melhores 3 a 5 entrem no prompt.

Rerankers comuns são **cross-encoders**: modelos que leem a pergunta e o trecho juntos e dão uma
nota de relevância. São mais precisos que o embedding, mas mais lentos, por isso rodam só nos
candidatos. Também dá para usar um LLM como reranker, ou um modelo de decisão como o
[Jev](jev.md). Em `comum/recuperacao.py`, `rerank_sobreposicao` é um reranker local simples.

## Analogia
O processo seletivo: a triagem de currículos (busca) é rápida e aceita 50; a entrevista
(reranker) é demorada e escolhe 3. Entrevistar os 5 mil candidatos seria inviável.

## Diagrama
```mermaid
flowchart LR
  Q[Pergunta] --> B[Busca rápida<br/>top-50]
  B --> RR[Reranker<br/>pergunta + trecho]
  RR --> T[Top-5 reordenado]
  T --> M((LLM))
```

## Quando usar
- O recall@50 é bom, mas o recall@5 é ruim: o trecho certo existe na lista, só que lá embaixo.
- O prompt tem espaço para poucos trechos (custo ou latência).
- Trechos parecidos competem (versões de um manual, produtos da mesma linha).

## Quando NÃO usar
- O recall@50 também é baixo: o reranker não acha o que a busca não trouxe. Arrume a busca.
- Latência muito apertada, e o ganho de ordem medido é pequeno.
- Poucos documentos: com 10 trechos, mande todos.

## Como medir
Compare **MRR** e **recall@k pequeno** (k = número de trechos que vão ao prompt) antes e depois do
reranker, no mesmo conjunto. Meça a latência adicionada por pergunta (p95). Confira a resposta
final nos evals: ordem melhor deveria virar acerto melhor; se não virou, o gargalo é outro.

## Erro comum
Colocar reranker por padrão, sem medir se a ordem era o problema. Outro erro: reranquear poucos
candidatos (top-5 → top-5), o que quase não muda nada. O reranker precisa de uma lista maior
para ter o que reordenar.

## Links oficiais
- Sentence Transformers, cross-encoders: https://www.sbert.net/docs/cross_encoder/usage/usage.html
- ADK, classificadores (Jev e outros): https://adk.dev/agents/models/classifiers/
- Artigo "Passage Re-ranking with BERT": https://arxiv.org/abs/1901.04085
