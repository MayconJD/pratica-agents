# 05 · Avaliador de respostas

> Ensina: evals, juiz LLM e seus vieses. Pré-requisito: [Evals](../../conceitos/evals.md).

## Problema
Você quer comparar duas versões de um agente em 500 perguntas abertas. Rotular à mão leva dias;
um juiz LLM leva minutos, mas tem vieses: prefere a resposta **mais longa**,
a que aparece **primeiro** e a do **próprio modelo**, e aprova a versão
errada com cara de rigor.

## Versão simples
`criar_simples()`: o juiz (`comum/juiz.py`) recebe pergunta e respostas A e B e escolhe uma.
Uma chamada.

## Como medir
```bash
python -m comum.evals projetos/05-avaliador-respostas
```
`dados/pares.json` tem 6 pares com o rótulo de uma pessoa (`humano`). O acerto do eval é a
**concordância do juiz com o humano**. Os pares foram montados para expor os vieses: a resposta
certa às vezes é a curta, às vezes a segunda.

## Versão melhorada
`criar_melhorada()`: duas mudanças, ambas medidas no mesmo conjunto:
1. **Referência** na rubrica: o juiz compara com uma resposta certa, em vez de julgar no escuro.
2. **Duas ordens**: julga (A, B) e (B, A). Se mudar de ideia, o veredito é "empate".
Custa o dobro de chamadas.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| concordância com humano | a medir | a medir |
| chamadas por par | 1 | 2 |

No modelo simulado, que imita os vieses, a simples concorda em 3 de 6 e a melhorada em 5 de 6. O
erro restante é instrutivo: a resposta errada repete palavras da referência ("capital da
Austrália"), e a sobreposição de palavras engana. Com juiz real: defina `MODELO_JUIZ` no `.env`,
diferente de `MODELO`, e rode o comando acima.

## Decisões guiadas
Rode `/study-guide 05`. A skill vai parar em:
1. **Critério objetivo ou juiz LLM?** (**crítica**) O que dá para verificar com `contem` e `tools`?
2. **Qual modelo julga?** Diferente do avaliado, para reduzir autopreferência.
3. **Como saber se o juiz é confiável?** Rotule 30 a 50 casos à mão (ponto de partida) e meça a concordância.
4. **Vale pagar o dobro pelas duas ordens?** Compare a taxa de inversão do seu juiz.

## Quando NÃO usar
Quando a resposta tem gabarito exato (número, data, classe): critério objetivo é mais barato e não
tem viés. Juiz LLM também não substitui revisão humana em domínios regulados.

## Desafio para PR
Adicione 10 pares em que a resposta certa é a mais longa, para não "ensinar" o contrário. Inclua
um critério de juiz por nota (1 a 5) e meça no PR a correlação com notas humanas.
