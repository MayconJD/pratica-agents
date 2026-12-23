# 01 · Assistente de FAQ

> Ensina: agente único, linha de base, tracing. Pré-requisitos: [Loop do agente](../../conceitos/loop-do-agente.md), [Evals](../../conceitos/evals.md), [Observabilidade](../../conceitos/observabilidade.md).

## Problema
A Loja Aurora (fictícia) recebe as mesmas 12 perguntas o dia todo: troca, frete, Pix. Um assistente
que responde errado sobre prazo de troca gera reclamação e reembolso. Pior que não responder é inventar.

## Versão simples
`criar_simples()`: um agente com o FAQ inteiro no prompt. É a linha de base: funciona, é fácil de
entender e mostra onde dói. O FAQ viaja inteiro em toda pergunta, e nada impede o modelo de
responder o que não está lá.

## Como medir
```bash
python -m comum.evals projetos/01-assistente-faq
python -m comum.cli perguntar projetos/01-assistente-faq "Tem frete grátis?" --versao melhorada
python -m comum.cli traces
```
O `evals.json` tem 6 perguntas do FAQ (o texto precisa conter o dado certo) e 2 fora do escopo
(precisa recusar). Os traces em `.traces/` mostram cada chamada e a tool.

## Versão melhorada
`criar_melhorada()`: uma mudança só. O agente consulta o FAQ pela tool `buscar_faq` e recusa
quando a busca não acha nada acima de `SCORE_MINIMO`. Custa uma chamada a mais ao LLM por pergunta.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| acerto | a medir | a medir |
| tokens médios | a medir | a medir |
| chamadas ao LLM | 1 | 2 |

Com modelo real: `MODELO=gemini-2.5-flash python -m comum.evals projetos/01-assistente-faq`.
Sem `.env`, o modelo simulado só prova que o pipeline funciona.

## Decisões guiadas
Rode `/study-guide 01`. A skill vai parar em:
1. **Um agente ou vários?** (**crítica**) Guia: [um ou vários](../../decisoes/um-ou-varios-agentes.md).
2. **FAQ no prompt ou por busca?** Depende do tamanho do FAQ e de quanto ele muda. Guia: [camada de conhecimento](../../decisoes/camada-de-conhecimento.md).
3. **O que fazer quando não há resposta?** Recusar, escalar para humano ou tentar mesmo assim, e quanto custa cada erro.
4. **O que registrar no trace?** Entrada, tools, tokens e latência; o que não pode ir para log (dados pessoais).

## Quando NÃO usar
Se as perguntas exigem dados do pedido do cliente (status, valor), FAQ não basta: precisa de tool
com acesso ao sistema e autenticação. Se o FAQ tem 5 perguntas fixas, um menu resolve sem LLM.

## Desafio para PR
Adicione 5 casos difíceis ao `evals.json` (sinônimos, erros de digitação) e ajuste `SCORE_MINIMO`.
Mostre no PR o acerto e a taxa de recusa indevida antes e depois.
