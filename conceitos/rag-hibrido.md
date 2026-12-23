# RAG híbrido

## O que é
RAG híbrido combina duas buscas e funde os resultados:
- **Lexical** (BM25): acha palavras exatas. Ótima para códigos de erro, nomes de produto, números
  de norma, siglas.
- **Vetorial** (embeddings): acha significado. Ótima para paráfrases ("não liga" ≈ "não acende").

A fusão mais usada é a **Reciprocal Rank Fusion (RRF)**: cada trecho ganha pontos pela posição em
cada lista (1 / (k + posição)), e os pontos são somados. Não exige calibrar escalas diferentes de
score. Em `comum/recuperacao.py`, `Hibrido([BM25(...), IndiceVetorial(...)])` faz isso.

## Analogia
Dois detetives: um procura impressões digitais exatas, o outro reconhece o jeito de agir. Cada
um sozinho deixa passar suspeitos; a lista combinada pega mais.

## Diagrama
```mermaid
flowchart LR
  Q[Pergunta] --> L[BM25<br/>lexical]
  Q --> V[Vetorial<br/>semântica]
  L --> F[Fusão RRF]
  V --> F
  F --> K[Top-k] --> M((LLM))
```

## Quando usar
- O RAG básico tem recall baixo em perguntas com termos exatos (códigos, modelos, artigos de lei).
- Os usuários misturam jargão técnico com linguagem do dia a dia.
- O custo extra é baixo: BM25 é barato e roda local.

## Quando NÃO usar
- O recall@k do vetorial já é alto no seu conjunto de evals: a fusão só adiciona complexidade.
- O problema é a **ordem** dos resultados, não a ausência: aí o próximo passo é [reranking](rag-reranking.md).
- O problema é a pergunta ter vários saltos: veja [RAG agêntico](rag-agentico.md).

## Como medir
Rode as três versões (lexical, vetorial, híbrida) sobre o **mesmo** conjunto de pares
pergunta → trecho e compare recall@k e MRR. Separe os casos por tipo (termo exato e paráfrase):
o híbrido costuma ganhar no total, mas o que interessa é **onde** ganha e se isso importa para
seus usuários. Some a latência da segunda busca.

## Erro comum
Fundir scores brutos somando BM25 e cosseno: estão em escalas diferentes, e um domina o outro.
Use fusão por posição (RRF) ou normalize antes. Outro erro: tokenizar sem tratar acentos e
maiúsculas no BM25, e então "manutenção" não casa com "manutencao".

## Links oficiais
- BM25 (Robertson e Zaragoza, fundamentos): https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf
- Reciprocal Rank Fusion (Cormack et al.): https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
- ADK, recuperação de arquivos: https://adk.dev/integrations/filesretrieval/
