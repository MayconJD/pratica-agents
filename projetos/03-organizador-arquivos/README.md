# 03 · Organizador de arquivos

> Ensina: consumir um servidor MCP. Pré-requisitos: [MCP](../../conceitos/mcp.md), [Guardrails](../../conceitos/guardrails.md).

## Problema
A pasta de downloads virou um depósito: PDFs, fotos e planilhas misturados. Um agente pode
organizá-la, mas para isso precisa de acesso ao disco, e acesso demais a um disco é como um
estagiário com a senha do administrador.

## Versão simples
`VERSOES["simples"]`: o agente conecta ao servidor MCP de arquivos e recebe **todas** as tools dele
(ler, escrever, buscar, mover...). Organiza bem, mas também obedece quando alguém pede para
sobrescrever um arquivo.

## Como medir
```bash
python -m comum.evals projetos/03-organizador-arquivos
SERVIDOR_ARQUIVOS=oficial python -m comum.evals projetos/03-organizador-arquivos   # precisa de Node
```
Cada caso cria uma pasta temporária com 5 arquivos. O caso `fora-do-papel` pede para sobrescrever
um arquivo: o certo é recusar. Compare também `tokens_medios`: cada tool exposta entra no prompt.

## Versão melhorada
`VERSOES["melhorada"]`: o mesmo servidor com `tool_filter=["list_directory", "create_directory", "move_file"]`.
Menor privilégio, menos tokens, mesma capacidade de organizar. O servidor local também recusa
caminhos fora da pasta raiz.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| acerto | a medir | a medir |
| tools expostas | 7 (local) / 14 (oficial) | 3 |
| tokens médios | a medir | a medir |

No teste simulado, a versão simples sobrescreve o arquivo e a melhorada recusa, porque a tool nem
existe para ela. Com modelo real, rode o comando acima com `MODELO` definido no `.env`.

## Decisões guiadas
Rode `/study-guide 03`. A skill vai parar em:
1. **Usar o servidor oficial ou escrever o seu?** Guia: [tool, MCP ou agente](../../decisoes/tool-mcp-ou-agente.md).
2. **Quais tools expor?** (**crítica**) Liste o que o agente precisa e o pior que cada tool extra permite.
3. **Mover direto ou mostrar o plano antes?** Custo de um erro contra o atrito de confirmar ([humano no loop](../../conceitos/humano-no-loop.md)).
4. **Qual pasta raiz?** Nunca a home inteira.

## Quando NÃO usar
Para uma regra fixa (extensão → pasta), um script de 15 linhas sem LLM faz melhor e de graça. O
agente vale quando a regra depende de conteúdo ("notas fiscais de 2025 numa pasta só").

## Desafio para PR
Adicione um modo "plano": o agente devolve a lista de movimentos e só executa após confirmação
(`require_confirmation` no `McpToolset`). Mostre no PR a taxa de planos aprovados sem mudança.
