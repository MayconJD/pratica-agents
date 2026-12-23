# 06 · Manual de produto

> Ensina: CAG e cache de contexto. Pré-requisitos: [CAG](../../conceitos/cag.md), [Custo de inferência](../../conceitos/custo-inferencia.md).

## Problema
O suporte da cafeteira fictícia CX-200 responde centenas de dúvidas por dia sobre um manual de
uma página. Montar um pipeline de RAG para isso é trabalho e risco (trecho errado, recall baixo)
sem necessidade: o manual cabe no contexto. O custo, porém, vem de reenviá-lo em toda pergunta.

## Versão simples
`criar_simples()`: CAG ingênuo. O manual vai inteiro na instrução, que **começa com a data e a
hora**. Responde bem, mas o começo do prompt muda a cada chamada, e o cache nunca acerta.

## Como medir
```bash
python -m comum.evals projetos/06-manual-produto
pytest projetos/06-manual-produto -k prefixo
```
O teste de prefixo captura o `system_instruction` de duas chamadas seguidas: igual é condição
para cache hit. Com Gemini real, leia `cached_content_token_count` nos metadados de uso.

## Versão melhorada
`criar_melhorada()`: um `App` com o manual em `static_instruction` (prefixo fixo), a data movida
para `instruction` (que vai depois) e `ContextCacheConfig` ligado. Mesma resposta, prefixo
estável.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| acerto | a medir | a medir |
| prefixo igual entre chamadas | não | sim (testado) |
| tokens em cache por pergunta | a medir | a medir |
| custo por 1.000 perguntas | a medir | a medir |

Com Gemini: `MODELO=gemini-2.5-flash python -m comum.evals projetos/06-manual-produto`.

## Decisões guiadas
Rode `/study-guide 06`. A skill vai parar em:
1. **CAG ou RAG?** (**crítica**) Quantos tokens tem o manual e com que frequência muda? Guia: [camada de conhecimento](../../decisoes/camada-de-conhecimento.md).
2. **O que é fixo e o que varia no prompt?** Ordem pensada para o cache ([engenharia de contexto](../../conceitos/engenharia-de-contexto.md)).
3. **TTL do cache?** Compare o intervalo entre perguntas com o tempo de vida do cache.
4. **E quando houver 40 manuais?** Um por agente, roteamento, ou RAG.

## Quando NÃO usar
Material que não cabe com folga na janela, que muda várias vezes por dia, ou volume tão baixo que o
cache expira antes de ser reaproveitado. Aí, compare com RAG ([projeto 07](../07-busca-documentos/README.md)).

## Desafio para PR
Some ao contexto mais dois manuais fictícios e meça, com modelo real, o acerto em perguntas sobre
detalhes do meio do texto. Em que tamanho a qualidade começa a cair? Traga a curva no PR.
