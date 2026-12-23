# Workflow fixo ou agente autônomo?

> Conceitos: [Loop do agente](../conceitos/loop-do-agente.md), [Humano no loop](../conceitos/humano-no-loop.md).
> Projetos: 02, 14, 18, 20.

Um **workflow** tem passos definidos em código (no ADK 2.x, um `Workflow` em grafo com nós e
rotas). Um **agente autônomo** decide os próprios passos no laço. Entre os dois há o meio-termo
mais comum: um workflow fixo em que **alguns nós** são agentes.

## Árvore de decisão
```mermaid
flowchart TB
  A{Os passos são conhecidos<br/>de antemão?} -- sim --> B{Algum passo precisa<br/>de julgamento em linguagem?}
  B -- não --> C[Código comum, sem LLM]
  B -- sim --> W[Workflow fixo com nós LLM]
  A -- não --> D{O erro é barato<br/>e reversível?}
  D -- sim --> AU[Agente autônomo com limite de passos]
  D -- não --> H[Agente + humano no loop nas ações]
  W --> E{Há etapas independentes?}
  E -- sim --> PA[Ramos paralelos no grafo]
  E -- não --> SE[Sequência]
  W --> F{Precisa refazer até ficar bom?}
  F -- sim --> LO[Laço com critério de saída e limite]
```

## Cenários
| Cenário | Escolha | Motivo |
|---|---|---|
| Gerar post: pauta → rascunho → revisão → publicação | workflow sequencial | ordem fixa, cada etapa testável |
| Revisar texto em 3 critérios independentes | workflow paralelo | menor latência, síntese no fim |
| Revisar até nota mínima | workflow em laço | critério de saída explícito, limite de voltas |
| Pesquisar um tema aberto na web | agente autônomo | caminho imprevisível |
| Reembolso de cliente | workflow + agente num nó + confirmação humana | dinheiro envolvido |

## Critérios mensuráveis
| Métrica | Workflow | Autônomo |
|---|---|---|
| Previsibilidade | variação de passos entre execuções ≈ 0 | medir p95 de passos |
| Custo | número fixo de chamadas | depende da pergunta |
| Acerto em casos fora do padrão | tende a cair | tende a se adaptar |
| Facilidade de teste | cada nó isolado | só ponta a ponta |

**Ponto de partida** (não é regra universal): se em mais de 80% dos casos do eval o agente
autônomo segue a mesma sequência de tools, transforme essa sequência em workflow e deixe a
autonomia só para o resto.

## Perguntas para o `/study-guide`
- Olhando os traces, quantos caminhos diferentes o agente realmente percorre?
- O que acontece de pior se um passo for executado na hora errada?
- Que critério objetivo encerra o laço de revisão?
