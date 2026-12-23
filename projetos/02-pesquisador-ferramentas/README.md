# 02 · Pesquisador com ferramentas

> Ensina: loop do agente, limite de passos. Pré-requisitos: [Loop do agente](../../conceitos/loop-do-agente.md), [Custo de inferência](../../conceitos/custo-inferencia.md).

## Problema
Moradores perguntam sobre serviços da cidade fictícia de Vale Azul: ônibus, coleta, IPTU. A
resposta está espalhada em páginas; o agente precisa buscar, ler e decidir se já sabe. Um agente
que não sabe parar repete buscas e a conta cresce sem a resposta melhorar.

## Versão simples
`criar_simples()`: agente com as tools `buscar` e `ler_pagina`, sem limite próprio. Funciona quando o
modelo é disciplinado.

## Como medir
```bash
python -m comum.evals projetos/02-pesquisador-ferramentas
pytest projetos/02-pesquisador-ferramentas -k teimoso
```
O critério `max_chamadas_llm` falha casos que gastaram voltas demais; `tools` confere se o agente
buscou e leu. O teste `teimoso` simula um modelo que repete a mesma busca para sempre.

## Versão melhorada
`criar_melhorada()`: mesma coisa + `limitar_passos(4)` (callback em `comum/limites.py`) + plano e regra
de parada na instrução. Ao estourar o limite, o agente **diz que parou**, em vez de inventar.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| acerto | a medir | a medir |
| chamadas ao LLM (p95) | a medir | a medir (máx. 4) |
| tokens com modelo teimoso | ~500 voltas (limite padrão do ADK) | 4 voltas |

A última linha vem do teste com modelo simulado, que mede o mecanismo e não a qualidade.
Com modelo real: `MODELO=gemini-2.5-flash python -m comum.evals projetos/02-pesquisador-ferramentas`.

## Decisões guiadas
Rode `/study-guide 02`. A skill vai parar em:
1. **Qual o limite de passos?** (**crítica**) Olhe o p95 de chamadas nos traces e o custo de cada volta.
2. **O que fazer ao estourar o limite?** Resposta parcial, recusa honesta ou escalar para humano.
3. **Workflow fixo ou autônomo?** Se todo caso faz buscar → ler → responder, um workflow basta. Guia: [workflow ou autônomo](../../decisoes/workflow-ou-autonomo.md).
4. **Como descrever as tools?** A docstring é o que o modelo lê para decidir.

## Quando NÃO usar
Se as perguntas sempre seguem o mesmo caminho, um workflow fixo é mais barato e previsível. Se o
conteúdo cabe no prompt, nem busca é necessária ([CAG](../../conceitos/cag.md)).

## Desafio para PR
Adicione uma tool `buscar_mais(consulta, pagina)` e casos que exijam duas páginas. Mostre no PR se o
limite de 4 passos ainda é adequado, com o p95 de chamadas antes e depois.
