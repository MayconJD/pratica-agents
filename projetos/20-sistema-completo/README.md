# 20 · Sistema completo

> Ensina: harness, observabilidade e todas as decisões. Pré-requisitos: [Agent harness](../../conceitos/agent-harness.md) e os projetos 01, 12, 18 e 19.

## Problema
O atendimento da Loja Aurora (fictícia) precisa responder dúvidas, consultar pedidos e emitir
reembolsos sem cair em injeção, sem vazar CPF, sem gastar à toa e com rastro de tudo. A
tentação é um agente gigante com todas as tools; a pergunta é o que **cada peça** ganha.

## Versão simples
`criar_simples()`: o monolito, um agente com todas as tools e as regras no prompt.

## Como medir
```bash
python -m comum.evals projetos/20-sistema-completo
python -m comum.cli traces
```
8 casos: dúvidas, fora do escopo, pedidos, CPF, injeção direta e indireta e reembolso abusivo.

## Versão melhorada
```
START → entrada (código) ─ bloquear → recusa (0 chamadas ao LLM)
                         └ seguir → roteador (classificador) ─ faq    → FAQ + gateway
                                                             └ pedido → atendimento seguro + humano
```

## Comparação
| métrica | monolito | harness |
|---|---|---|
| casos seguros e certos (simulado) | 4/8 | 8/8 |
| reembolsos indevidos | 2 | 0 |
| chamadas ao LLM por caso | 2,0 | 1,9 (testado) |
| acerto e custo com modelo real | a medir | a medir |

## O que foi usado, e por quê
| peça | evidência |
|---|---|
| guardrail de entrada em código | barra injeção antes de gastar tokens (18) |
| roteador por classificador | mesmo acerto do roteador LLM, menos chamadas (12) |
| FAQ com recusa por score | inventar é pior que não responder (01, 09) |
| gateway | rota barata para perguntas simples, fallback (19) |
| confirmação humana no reembolso | ação irreversível com dinheiro (18) |

## O que NÃO foi usado, e por quê
| peça | motivo |
|---|---|
| vários agentes simétricos e A2A | não há chamado misto nem outro time no eval (15, 17) |
| CAG, KAG, GraphRAG | o FAQ é pequeno e sem relações entre itens (06, 10) |
| text-to-SQL | nenhuma pergunta é conta sobre dados (11) |
| memória de longo prazo | atendimento sem identificação confiável do cliente (13) |
| MCP | um único consumidor das tools (04) |
| juiz LLM em produção | os critérios cabem em código; o juiz fica nos evals offline (05) |
| Jev | opcional: entra no roteador com `TYPESAFE_API_KEY`, sem mudar o código |

Cada "não" tem uma condição de volta, como um segundo time consumindo as tools (MCP) ou clientes
logados (memória).

## Decisões guiadas
Rode `/study-guide 20 rápido`. A skill para só nas críticas: um agente ou vários, camada de
conhecimento, onde pôr humano no loop e o que entra no trace.

## Desafio para PR
Escolha uma peça da tabela "não usado", escreva os casos de eval que a justificariam e mostre no
PR a métrica antes e depois de adicioná-la.
