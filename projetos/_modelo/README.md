# NN · Nome do projeto

> Ensina: o conceito central. Pré-requisitos: [Evals](../../conceitos/evals.md).

## Problema
Uma situação real, em 2 ou 3 frases, com quem sofre e quanto custa errar.

## Versão simples
O menor agente que resolve. Por que começar por ela.

## Como medir
`python -m comum.evals projetos/NN-nome` e o que cada critério do `evals.json` verifica.

## Versão melhorada
Uma única mudança, motivada por uma falha medida na versão simples.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| acerto | a medir | a medir |

Com modelo real: `MODELO=gemini-2.5-flash python -m comum.evals projetos/NN-nome`.

## Decisões guiadas
Rode `/study-guide NN-nome`. A skill vai parar em:
1. **Decisão**: pergunta que a pessoa precisa responder sobre o cenário dela.

## Quando NÃO usar
Situações em que esta arquitetura é a escolha errada.

## Desafio para PR
Uma melhoria medível. Abra o PR com o resultado dos evals antes e depois.
