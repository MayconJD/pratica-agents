# 14 · Linha editorial

> Ensina: workflow sequencial, paralelo e em laço. Pré-requisitos: guia [workflow ou autônomo](../../decisoes/workflow-ou-autonomo.md), [Loop do agente](../../conceitos/loop-do-agente.md).

## Problema
A Loja Aurora (fictícia) publica posts curtos todo dia. A linha editorial tem regras claras: até 80
palavras, preço igual ao catálogo, nenhuma palavra proibida ("imperdível", "garantido") e chamada
para ação no fim. Um redator LLM entusiasmado quebra pelo menos uma regra com frequência, e um
preço errado publicado vira obrigação de venda.

## Versão simples
`criar_simples()`: um agente escreve o post numa chamada, com as regras na instrução.

## Como medir
```bash
python -m comum.evals projetos/14-linha-editorial
```
Os critérios são as regras da linha editorial: `contem` (CTA e preço certo), `nao_contem`
(proibidas) e `max_palavras`.

## Versão melhorada
`criar_melhorada()`: um `Workflow` em grafo com os três padrões:
```
START → rascunho (LLM) → [tom | fatos | seo] em paralelo → junta → editor
editor → "refazer" → rascunho (com feedback no estado)      ← laço, máx. 3 voltas
editor → "publicar" → publicar
```
Os revisores são **funções Python**, porque as regras cabem em código: são grátis, instantâneos e
nunca "esquecem" uma regra. O LLM fica só onde precisa de linguagem: escrever.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| posts dentro da linha (simulado) | 0/3 | 3/3 |
| posts dentro da linha (real) | a medir | a medir |
| chamadas ao LLM por post | 1 | 1 + refações (testado: 2) |
| p95 de voltas | n/a | a medir |

O redator simulado erra sempre no primeiro rascunho e corrige com feedback: o teste prova o laço,
não a taxa de erro de um modelo real.

## Decisões guiadas
Rode `/study-guide 14`. A skill vai parar em:
1. **Workflow ou agente autônomo?** (**crítica**) Os passos são sempre os mesmos?
2. **Revisor em código ou em LLM?** Que regra não cabe em código (tom de voz)?
3. **Paralelo ou sequencial?** Os revisores dependem um do outro?
4. **Critério de saída do laço?** Quantas voltas no máximo, e o que fazer ao estourar (humano revisa).

## Quando NÃO usar
Um texto por semana, revisado por uma pessoa: o workflow é mais código para manter do que trabalho
poupado. Se o redator já acerta 99% sozinho (meça), o laço só soma latência.

## Desafio para PR
Adicione um revisor de tom por LLM juiz (veja o [projeto 05](../05-avaliador-respostas/README.md)) para
"tom acolhedor". Meça no PR quantas voltas extras ele causa e se a concordância com um humano justifica o custo.
