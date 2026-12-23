# Observabilidade

## O que é
Observabilidade é conseguir responder "o que o agente fez e por quê" depois que ele fez. Ela
tem quatro sinais:
- **Traces**: a árvore de passos de uma execução (chamada ao modelo, tool, subagente), com duração.
- **Logs**: eventos com detalhes (entrada, erro, decisão de rota).
- **Métricas**: números agregados no tempo (latência p95, tokens por dia, taxa de erro, custo).
- **Feedback**: o sinal do usuário (útil ou não, escalou para humano).

O ADK emite traces OpenTelemetry. Neste repositório, `comum/tracing.py` grava spans em
`.traces/*.jsonl` para você ver a estrutura sem instalar nada: `python -m comum.cli traces`.

## Analogia
A caixa-preta e o painel do avião. O painel (métricas) avisa que algo está errado agora; a
caixa-preta (traces e logs) explica o que aconteceu, passo a passo.

## Diagrama
```mermaid
flowchart TB
  R[Pedido] --> S0[span: agente]
  S0 --> S1[span: chamada LLM 1]
  S0 --> S2[span: tool buscar]
  S0 --> S3[span: chamada LLM 2]
  S0 --> X[(traces + logs)]
  X --> M[Métricas agregadas]
  F[Feedback do usuário] --> M
  M --> A[Alerta e novos casos de eval]
```

## Quando usar
Desde o projeto 01. Sem trace, depurar agente é adivinhar: você vê a resposta errada, mas não
vê que a tool devolveu vazio ou que o modelo deu 7 voltas.

## Quando NÃO usar
Não registre tudo para sempre. Prompts e respostas podem ter dados pessoais: aplique mascaramento,
retenção curta e controle de acesso (LGPD). E evite instrumentar com detalhe extremo um protótipo
que ainda não tem usuário: comece com o que responde às suas perguntas de depuração.

## Como medir
- **Tempo para diagnóstico**: quanto você leva do relato da falha até a causa, olhando o trace.
- **Cobertura**: toda chamada de modelo e tool aparece como span? Spans órfãos indicam furo.
- **Sobrecarga**: latência adicionada pela instrumentação.
- **Ciclo de melhoria**: quantas falhas de produção viraram casos de eval no mês.

## Erro comum
Ter traces e nunca olhar. Observabilidade útil termina em ação: um painel com p95 e taxa de
erro, um alerta quando o custo diário foge do normal, e a rotina de transformar falhas reais em
casos do `evals.json`.

## Links oficiais
- ADK, observabilidade: https://adk.dev/observability/
- ADK, traces: https://adk.dev/observability/traces/
- OpenTelemetry, convenções para GenAI: https://opentelemetry.io/docs/specs/semconv/gen-ai/
