# 04 · API própria como MCP

> Ensina: criar um servidor MCP. Pré-requisitos: [MCP](../../conceitos/mcp.md), guia [tool, MCP ou agente](../../decisoes/tool-mcp-ou-agente.md).

## Problema
A Loja Aurora (fictícia) tem uma API de pedidos. O assistente do site, o bot do WhatsApp e o
agente do time interno querem consultá-la. Reescrever a integração em cada um triplica bugs e
auditoria; expor a API uma vez como servidor MCP resolve, desde que o reuso seja real.

## Versão simples
`criar_function_tool()`: o agente chama `consultar_pedido` e `pedidos_do_cliente` como funções Python.

## Como medir
```bash
python -m comum.evals projetos/04-api-como-mcp
npx @modelcontextprotocol/inspector python projetos/04-api-como-mcp/servidor_pedidos.py
```
Compare acerto, latência e tokens. O inspector mostra o que um cliente MCP qualquer enxerga.

## Versão melhorada
`criar_mcp()`: as **mesmas funções**, registradas em `servidor_pedidos.py` com `MCPServer` (SDK `mcp`
2.x), consumidas por `McpToolset` via stdio. A lógica não muda; muda quem pode reutilizá-la.
O servidor é só leitura e valida o formato do número antes de consultar.

## Comparação
| métrica | function_tool | mcp |
|---|---|---|
| acerto | a medir | a medir |
| latência p50 | a medir | a medir (+ processo e serialização) |
| tokens médios | a medir | a medir (a resposta MCP vem num envelope maior) |
| clientes que podem reusar | 1 | qualquer cliente MCP |

Com modelo real: `MODELO=gemini-2.5-flash python -m comum.evals projetos/04-api-como-mcp`.

## Decisões guiadas
Rode `/study-guide 04`. A skill vai parar em:
1. **Function tool ou MCP?** (**crítica**) Quem é o segundo consumidor real?
2. **stdio ou HTTP?** stdio para uso local; HTTP (streamable) com autenticação para uso remoto.
3. **Que tools expor?** Só leitura agora; cancelar pedido exigiria confirmação humana ([humano no loop](../../conceitos/humano-no-loop.md)).
4. **Que dado não pode sair?** O e-mail do cliente não volta em `consultar_pedido`: decida o que cada tool revela.

## Quando NÃO usar
Um único agente usando a API: function tool é mais simples, mais rápida e mais fácil de testar.
Lógica que muda junto com o agente, no mesmo deploy: o servidor separado só adiciona atrito.

## Desafio para PR
Exponha `pedidos_do_cliente` também como **resource** MCP e um prompt pronto ("resuma os pedidos do
cliente X"). Meça no PR a latência por chamada via stdio contra function tool, em 50 chamadas.
