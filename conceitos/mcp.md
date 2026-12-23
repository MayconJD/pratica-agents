# MCP (Model Context Protocol)

## O que é
MCP é um protocolo aberto que padroniza como uma aplicação de IA descobre e usa **tools**,
**recursos** (dados para leitura) e **prompts** oferecidos por um servidor. Um servidor MCP
escrito uma vez funciona em qualquer cliente compatível: ADK, Claude Code, IDEs.

O transporte pode ser **stdio** (o cliente inicia o servidor como processo local) ou **HTTP**
(servidor remoto, com autenticação). No ADK, o `McpToolset` conecta um agente a um servidor MCP
e transforma as tools dele em tools do agente.

## Analogia
É a tomada padrão. Antes, cada aparelho tinha um plugue diferente para cada casa. Com a tomada
padrão, qualquer aparelho liga em qualquer parede, mas você ainda precisa saber se o aparelho
aguenta a voltagem: o padrão não garante segurança.

## Diagrama
```mermaid
flowchart LR
  AG[Agente ADK] --> C[McpToolset<br/>cliente MCP]
  C -- stdio ou HTTP --> S1[Servidor MCP<br/>arquivos]
  C -- stdio ou HTTP --> S2[Servidor MCP<br/>sua API]
  S1 --> T1[listar, mover, ler]
  S2 --> T2[consultar pedido]
```

## Quando usar
- A mesma capacidade será usada por vários agentes ou vários clientes (reuso entre times).
- Já existe um servidor MCP confiável para o sistema (arquivos, banco, GitHub).
- Você quer separar quem mantém a integração de quem mantém o agente.

## Quando NÃO usar
- A tool é uma função de 10 linhas usada por um único agente: uma function tool é mais simples,
  mais rápida e mais fácil de testar.
- O servidor é de terceiro e você não auditou o que ele faz: MCP executa código e acessa dados.
- A latência do processo extra ou da rede não cabe no orçamento da tarefa.

## Como medir
- **Latência por chamada** de tool: MCP via stdio ou HTTP contra a mesma lógica em function tool.
- **Taxa de erro** de conexão e de timeout.
- **Escolha de tool**: servidores com muitas tools poluem o contexto. Compare o acerto de
  escolha com todas as tools expostas contra um filtro (`tool_filter`) só com as necessárias.
- **Tokens de entrada**: cada descrição de tool entra no prompt de toda chamada.

## Erro comum
Expor o servidor inteiro ao agente. Um servidor de arquivos com escrita e exclusão, conectado
sem filtro e sem pasta raiz restrita, dá ao modelo poder de apagar o que não devia. Filtre as tools,
restrinja diretórios e exija confirmação para ações destrutivas.

## Links oficiais
- Especificação e guias: https://modelcontextprotocol.io/
- ADK, MCP tools: https://adk.dev/tools-custom/mcp-tools/
- ADK, agente como servidor MCP: https://adk.dev/tools-custom/mcp-tools/agent-as-server/
