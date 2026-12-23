# 16 · Equipe de pesquisa

> Ensina: coordenador, contexto próprio, síntese. Pré-requisitos: [Sistemas multiagentes](../../conceitos/multiagentes.md), [Engenharia de contexto](../../conceitos/engenharia-de-contexto.md), [projeto 02](../02-pesquisador-ferramentas/README.md).

## Problema
"Sou novo em Vale Azul: como funciona o ônibus 12 no sábado, a coleta de recicláveis e o desconto
do IPTU?" São três pesquisas independentes numa frase. Um pesquisador único busca a frase inteira,
lê uma página e responde um terço da pergunta.

## Versão simples
`criar_simples()`: o pesquisador do projeto 02 (com limite de passos) recebe a pergunta composta.

## Como medir
```bash
python -m comum.evals projetos/16-equipe-pesquisa
```
Cada caso exige três fatos, de três páginas diferentes. Faltar um é falhar.

## Versão melhorada
`criar_melhorada()`, um `Workflow`:
```
START → planejar (LLM) → dividir (código) → pesquisadores × N (parallel_worker) → sintetizar (LLM)
```
- **Coordenador**: `planejar` quebra a pergunta; `dividir` valida o JSON e corta em 4 sub-perguntas.
- **Contexto próprio**: cada pesquisador vê só a sua sub-pergunta, e não o trabalho dos outros.
- **Síntese**: junta os achados sem inventar.

Achado durante a construção: o limite de passos usava estado `temp:`, compartilhado por toda a
invocação, e os três pesquisadores paralelos paravam juntos. Agora `comum/limites.py` conta os
passos pelo contexto de cada agente.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| perguntas completas (simulado) | 0/2 | 2/2 |
| chamadas ao LLM por pergunta | 3 (testado) | 11 (testado) |
| latência p50 | a medir | a medir (paralelo) |
| completude (modelo real) | a medir | a medir |

O custo cresce com o número de sub-perguntas; o paralelismo segura a latência, mas não a conta.

## Decisões guiadas
Rode `/study-guide 16`. A skill vai parar em:
1. **A pergunta é mesmo divisível?** (**crítica**) Sub-perguntas que dependem uma da outra pedem sequência, não paralelo.
2. **Quantos pesquisadores no máximo?** `MAX_SUBPERGUNTAS` é ponto de partida; meça custo contra completude.
3. **Planejamento por LLM ou por regra?** Valide a saída do LLM em código, sempre.
4. **O que a síntese pode descartar?** Contradições entre achados precisam aparecer, não sumir.

## Quando NÃO usar
Perguntas de um assunto só, ou cujas partes dependem uma da outra ("qual o fornecedor do produto
mais vendido?"): aí é um agente com mais passos, não uma equipe.

## Desafio para PR
Faça a síntese citar a página de cada fato e adicione um caso em que duas páginas se contradizem.
Mostre no PR se a síntese expõe a contradição.
