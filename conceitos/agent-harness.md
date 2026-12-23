# Agent harness

## O que é
O harness é tudo o que fica em volta do modelo e transforma um LLM em um sistema confiável:
**plano** (o que fazer e em que ordem), **memória** (o que lembrar entre turnos e sessões),
**tools** (o que pode fazer), **estado** (onde está na tarefa), **regras** (guardrails, limites,
permissões) e **evals** (como saber se está funcionando). Trocar o modelo sem mexer no harness
muda pouco; um harness ruim estraga o melhor modelo.

No ADK, o harness aparece como `Workflow`, sessões e estado, callbacks e plugins, `McpToolset`,
serviços de memória e o módulo de avaliação.

## Analogia
O modelo é o motor; o harness é o carro: direção, freio, painel, cinto. Motor potente sem freio
não é um carro melhor, é um acidente mais rápido.

## Diagrama
```mermaid
flowchart TB
  subgraph Harness
    PL[Plano] --- ES[Estado]
    ME[Memória] --- TO[Tools]
    RE[Regras e guardrails] --- EV[Evals e traces]
  end
  U[Usuário] --> RE
  RE --> M((LLM))
  M --> TO
  TO --> ES
  ES --> M
  M --> EV
```

## Quando usar
Sempre que o agente vai a produção. O tamanho do harness acompanha o risco: um FAQ interno pede
evals e traces; um agente que executa pagamentos pede tudo, com humano no loop.

## Quando NÃO usar
Não existe "sem harness", mas existe harness desproporcional: memória de longo prazo num chat
sem usuário identificado, ou cinco camadas de guardrail num protótipo sem usuário real. Adicione
cada peça quando um eval ou incidente mostrar a falta dela.

## Como medir
- Cobertura: cada peça do harness tem pelo menos um caso em `evals.json` que falharia sem ela?
- Tempo para diagnosticar uma falha a partir do trace.
- Regressão ao trocar de modelo: rode os mesmos evals com `MODELO` diferente. Um bom harness
  limita a variação.

## Erro comum
Tratar o prompt como o harness inteiro: regras só em texto ("nunca faça X") sem nenhuma
verificação em código. Regras críticas precisam de checagem determinística (callback, validação,
permissão da tool); o prompt é a primeira linha, não a única.

## Links oficiais
- ADK, callbacks: https://adk.dev/callbacks/
- ADK, plugins: https://adk.dev/plugins/
- ADK, sessões e estado: https://adk.dev/sessions/
- Anthropic, construindo agentes eficazes: https://www.anthropic.com/engineering/building-effective-agents
