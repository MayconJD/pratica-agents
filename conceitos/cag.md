# CAG (Cache-Augmented Generation)

## O que é
CAG é colocar **todo o conhecimento necessário no contexto** do modelo, de uma vez, e reaproveitar
esse contexto entre as perguntas com **cache de prompt** ou **cache de contexto**. Não há busca,
índice nem chunking: o manual inteiro está lá, e o modelo encontra o que precisa.

A viabilidade vem de janelas grandes e do cache: o prefixo fixo (instrução + manual) é
processado uma vez e cobrado com desconto nas chamadas seguintes, enquanto o cache estiver vivo.

## Analogia
O técnico que leva o manual inteiro na maleta, já aberto e marcado. Não precisa ligar para o
arquivo central (busca) a cada dúvida, mas a maleta tem tamanho limitado.

## Diagrama
```mermaid
flowchart LR
  M[Manual inteiro] --> P[Prefixo fixo do prompt]
  P --> C[(Cache de contexto)]
  Q1[Pergunta 1] --> L((LLM))
  Q2[Pergunta 2] --> L
  C --> L
  L --> R[Respostas]
```

## Quando usar
- O conhecimento **cabe** na janela com folga e muda pouco (manual de produto, política interna).
- Muitas perguntas sobre o mesmo material em pouco tempo: o cache se paga.
- Você quer evitar o trabalho e os erros de recuperação (chunk errado, recall baixo).

## Quando NÃO usar
- O material não cabe, ou ocupa tanto da janela que a qualidade cai.
- O conteúdo muda a toda hora: o cache invalida e você paga o preço cheio sempre.
- Você precisa de citação precisa por trecho e controle de acesso por documento: RAG facilita.
- Volume baixo de perguntas: o cache expira antes de ser reaproveitado.

## Como medir
- **Acerto** contra a versão RAG no mesmo `evals.json`.
- **Tokens de entrada** por pergunta e **taxa de cache hit** (metadados de uso).
- **Latência**: o primeiro pedido (cache frio) contra os seguintes (cache quente).
- **Custo por pergunta certa** nas duas versões, com o volume real de perguntas por hora.

## Erro comum
Colocar algo variável no início do prompt (data, nome do usuário) e quebrar o cache em toda
chamada. O que é fixo vai primeiro; o que varia vai no fim. Outro erro: assumir que "cabe na
janela" significa "o modelo usa bem": teste perguntas sobre detalhes do meio do material.

## Links oficiais
- ADK, cache de contexto: https://adk.dev/context/caching/
- Artigo "Don't Do RAG: When Cache-Augmented Generation is All You Need": https://arxiv.org/abs/2412.15605
- Gemini API, cache de contexto: https://ai.google.dev/gemini-api/docs/caching
