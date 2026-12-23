# 15 · Um contra vários

> Ensina: a mesma tarefa em 1 e N agentes, com medição. Pré-requisitos: guia [um ou vários agentes](../../decisoes/um-ou-varios-agentes.md), [Sistemas multiagentes](../../conceitos/multiagentes.md).

## Problema
Pedidos de orçamento corporativo da Loja Aurora (fictícia) têm três partes: preço com desconto por
volume, prazo por cidade e gravação de logo. Parece pedir "um agente por parte". Parece. A
pergunta deste projeto é: **a divisão ganha o quê, e custa quanto?**

## Versão simples
`um_agente`: um agente com 3 tools, chamadas na mesma volta. Duas chamadas ao LLM por pedido.

## Como medir
```bash
python -m comum.evals projetos/15-um-contra-varios
```
O mesmo `evals.json` roda nas duas versões, com os valores corretos calculados à mão. Olhe as
quatro colunas que o guia pede: acerto, tokens, latência e taxa de falha.

## Versão com vários agentes
`varios_agentes`: um `Workflow` com 3 especialistas **em paralelo**, cada um com uma tool e
contexto próprio, mais um sintetizador. É a arquitetura "bonita no diagrama".

## Comparação
| métrica | um agente | vários agentes |
|---|---|---|
| acerto (simulado) | 3/3 | 3/3 |
| chamadas ao LLM por pedido | 2 (testado) | 7 (testado) |
| tokens médios | a medir | a medir |
| latência p50 e p95 | a medir | a medir |
| acerto (modelo real) | a medir | a medir |

`decidir()` aplica o guia aos números: com acerto igual, **fica um agente**. As chamadas vêm da
arquitetura, por isso valem também com modelo real. O acerto real é a medir:
`MODELO=... python -m comum.evals projetos/15-um-contra-varios`.

## Decisões guiadas
Rode `/study-guide 15`. A skill vai parar em:
1. **Que evidência justificaria dividir?** (**crítica**) Tarefas paralelas lentas, contextos que se atrapalham, tools demais, permissões distintas.
2. **Qual o ganho mínimo de acerto?** O `ganho_minimo` de `decidir()` é ponto de partida (5 pontos); quanto vale um ponto no seu negócio?
3. **O paralelo reduziu a latência?** Paralelo ajuda o p50 e pode piorar o p95.
4. **O que o sintetizador perde?** Cada passagem entre agentes comprime informação.

## Quando NÃO usar
Vários agentes para tarefas curtas com tools rápidas, como esta. Divida quando um agente com
30 tools começar a errar a escolha, ou quando as permissões precisarem ser separadas.

## Desafio para PR
Crie uma variação em que o agente único erra: 25 tools parecidas (veja a [triagem do projeto 17](../17-triagem-chamados/README.md)).
Traga no PR a tabela das quatro métricas nas duas versões e o veredito de `decidir()`.
