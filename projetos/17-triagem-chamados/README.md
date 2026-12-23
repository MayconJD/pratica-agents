# 17 · Triagem de chamados

> Ensina: multiagente simétrico x assimétrico, A2A. Pré-requisitos: [Sistemas multiagentes](../../conceitos/multiagentes.md), [A2A](../../conceitos/a2a.md).

## Problema
Os chamados do SaaS fictício Nimbus Cloud caem em financeiro, técnico ou comercial. Boa parte
traz **dois problemas** ("o app trava e fui cobrado duas vezes"). E o financeiro é de outro time,
com deploy próprio: ele não quer seu agente dentro do código de ninguém.

## Versão simples (assimétrica)
`criar_simples()`: um coordenador lê o chamado e transfere para **um** especialista. Previsível e
barato, mas o chamado misto sai com metade resolvida.

## Como medir
```bash
python -m comum.evals projetos/17-triagem-chamados
python projetos/17-triagem-chamados/servidor.py      # serviço A2A real na porta 8001
```
3 chamados de uma área e 2 mistos. Olhe acerto e chamadas ao LLM (os saltos).

## Versão melhorada (simétrica)
`criar_melhorada()`: os especialistas são **pares**. Cada um resolve a sua parte e, se o chamado
tiver assunto de outra área ainda não tratado, transfere para o colega. `MAX_SALTOS` evita o
pingue-pongue.

**A2A**: `app_financeiro()` publica o especialista com `to_a2a` (Agent Card em
`/.well-known/agent-card.json`), e `financeiro_remoto()` o consome com `RemoteA2aAgent`. O teste
faz a chamada completa por HTTP em memória (`httpx.ASGITransport`), sem rede.

## Comparação
| métrica | assimétrico | simétrico |
|---|---|---|
| chamados resolvidos (simulado) | 3/5 | 5/5 |
| chamadas ao LLM por chamado | 2,0 (testado) | 2,4 (testado) |
| resolvidos (modelo real) | a medir | a medir |
| latência com financeiro via A2A | a medir | a medir |

As chamadas vêm da arquitetura; quanto um modelo real acerta é "a medir".

## Decisões guiadas
Rode `/study-guide 17`. A skill vai parar em:
1. **Quantos chamados são mistos?** (**crítica**) Se forem 2%, o assimétrico com reabertura manual pode bastar.
2. **Simétrico ou assimétrico?** Flexibilidade contra previsibilidade e risco de laço.
3. **Subagente local ou A2A?** Guia: [tool, MCP ou agente](../../decisoes/tool-mcp-ou-agente.md). Mesmo time e mesmo deploy pedem local.
4. **Como rastrear um chamado que passou por 3 agentes?** Trace com o mesmo id em todos os saltos.

## Quando NÃO usar
A2A dentro de um único time e processo é latência e falha de rede sem ganho. Pares simétricos sem
limite de saltos podem ficar passando o chamado de um para o outro.

## Desafio para PR
Faça o coordenador da versão simples consumir o financeiro **via A2A** e meça no PR a latência
adicionada por chamado, com o servidor rodando localmente.
