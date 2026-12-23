# 08 · Suporte técnico

> Ensina: RAG híbrido e reranking. Pré-requisitos: [RAG híbrido](../../conceitos/rag-hibrido.md), [Reranking](../../conceitos/rag-reranking.md), guia [qual RAG](../../decisoes/qual-rag.md).

## Problema
Clientes do roteador fictício Aurora R5 escrevem de dois jeitos: com o código exato ("E-204") ou
com palavras próprias ("quero zerar tudo"). Um tipo de busca costuma falhar no outro jeito.

## Versão simples
`VERSOES["simples"]`: busca vetorial, top-3, sobre a base `dados/kb.md` fatiada por seção.

## Como medir
```bash
python projetos/08-suporte-tecnico/agent.py         # recall@3 e MRR + nível recomendado
python -m comum.evals projetos/08-suporte-tecnico   # resposta final
```
`dados/consultas.json` mistura 4 consultas por código e 8 por descrição.

## Versões melhoradas
- `hibrido`: BM25 + vetorial com fusão RRF.
- `melhorada`: híbrido com 12 candidatos + reranker local (`rerank_sobreposicao`), 3 vão ao prompt.

## Comparação
Busca medida com `EMBEDDINGS=hash`, k=3:

| nível | recall@3 | MRR |
|---|---|---|
| vetorial | 0,92 | 0,78 |
| híbrido | 0,92 | 0,75 |
| híbrido + rerank | 0,92 | 0,75 |

**Leitura honesta:** aqui subir de nível não ganhou nada. O embedding `hash` já é lexical, então
o BM25 não traz informação nova, e `recomendar_nivel()` escolhe o vetorial. As falhas que sobram
("visitas" → "convidados", "zerar" → "restaurar") são de **sinônimo**, e nenhuma busca lexical
resolve isso. O próximo experimento é trocar o embedding, não empilhar camadas:
`EMBEDDINGS=sentence-transformers python projetos/08-suporte-tecnico/agent.py` (a medir). Com
embedding semântico, é aí que o híbrido costuma ajudar nos códigos exatos.

## Decisões guiadas
Rode `/study-guide 08`. A skill vai parar em:
1. **Qual o gargalo: recall, ordem ou vocabulário?** (**crítica**) Leia as falhas antes de escolher a técnica.
2. **Híbrido vale a segunda busca?** Só se o ganho de MRR passar do seu limiar (`ganho_minimo`, ponto de partida 0,05).
3. **Quantos candidatos para o reranker?** Poucos demais e não há o que reordenar.
4. **Reranker local ou cross-encoder?** Latência contra precisão, medida no seu conjunto.

## Quando NÃO usar
Base pequena, com consultas que já acertam no vetorial: cada camada soma latência e manutenção sem
retorno. Se o problema é sinônimo, mude o embedding ou adicione um glossário antes de empilhar camadas.

## Desafio para PR
Rode com `EMBEDDINGS=sentence-transformers` e traga no PR a tabela dos três níveis. Depois, troque
`rerank_sobreposicao` por um `CrossEncoder` e meça o ganho de MRR e a latência p95.
