# Tool simples, MCP ou outro agente?

> Conceitos: [MCP](../conceitos/mcp.md), [A2A](../conceitos/a2a.md), [Sistemas multiagentes](../conceitos/multiagentes.md).
> Projetos: 03, 04, 16, 17.

Três formas de dar uma capacidade nova ao agente:
- **Function tool**: uma função Python no mesmo processo.
- **Servidor MCP**: a capacidade vira um serviço reutilizável por qualquer cliente MCP.
- **Outro agente**: subagente local ou remoto via A2A, que raciocina por conta própria.

## Árvore de decisão
```mermaid
flowchart TB
  A{A capacidade é determinística?<br/>mesma entrada, mesma saída} -- sim --> B{Será reutilizada por outros<br/>agentes, times ou clientes?}
  B -- não --> FT[Function tool]
  B -- sim --> MCP[Servidor MCP]
  A -- não --> C{Precisa de vários passos,<br/>julgamento ou diálogo próprio?}
  C -- não --> FT2[Tool que chama o LLM uma vez]
  C -- sim --> D{Mesmo time e mesmo processo?}
  D -- sim --> SUB[Subagente local]
  D -- não --> A2A[Agente remoto via A2A]
```

## Cenários
| Capacidade | Escolha | Motivo |
|---|---|---|
| Calcular frete por CEP | function tool | determinística, um só agente |
| Consultar o ERP da empresa por 5 agentes | MCP | um servidor, vários clientes, uma auditoria |
| Organizar arquivos com servidor oficial | MCP existente | não reescreva o que já existe e é mantido |
| Escrever o parecer de um caso jurídico | subagente | vários passos, contexto próprio |
| Análise de crédito mantida por outro time | A2A | outro time, outro ciclo de deploy |

## Critérios mensuráveis
| Métrica | Function tool | MCP | Agente |
|---|---|---|---|
| Latência por chamada | menor | + processo ou rede | + uma ou mais chamadas ao LLM |
| Custo | zero de tokens extras | descrições no prompt | tokens do outro agente |
| Testabilidade | teste unitário | teste do servidor + contrato | evals próprios |
| Reuso | baixo | alto | alto |

**Ponto de partida** (não é regra universal): só promova uma function tool a MCP quando houver
pelo menos um segundo consumidor real, e só troque tool por agente quando um eval mostrar que a
tarefa exige mais de um passo de julgamento.

## Perguntas para o `/study-guide`
- Quem mais, além deste agente, vai usar essa capacidade nos próximos 6 meses?
- Se ela falhar, quem é acionado, e como você vai saber?
- Que parte é cálculo e que parte é julgamento?
