# A2A (Agent2Agent)

## O que é
A2A é um protocolo aberto para **agentes conversarem com agentes** que rodam em outros
serviços, feitos por outros times ou outros frameworks. Cada agente publica um **Agent Card**
(nome, habilidades, endereço, autenticação) e recebe **tarefas** por HTTP, devolvendo mensagens e
artefatos, inclusive em tarefas longas com atualizações de status.

A diferença para o [MCP](mcp.md): MCP conecta um agente a **tools e dados**; A2A conecta um
agente a **outro agente**, que tem raciocínio próprio e pode negociar, pedir esclarecimento e
demorar. No ADK, `to_a2a` expõe um agente e `RemoteA2aAgent` consome um agente remoto como se
fosse um subagente local.

## Analogia
MCP é usar uma ferramenta da caixa; A2A é ligar para o departamento jurídico de outra empresa.
Você não controla como eles trabalham, só o pedido e a resposta.

## Diagrama
```mermaid
sequenceDiagram
  participant T as Agente de triagem
  participant C as Agent Card (remoto)
  participant F as Agente financeiro (outro serviço)
  T->>C: GET /.well-known/agent-card.json
  C-->>T: habilidades, endpoint, auth
  T->>F: tarefa: "estorno duplicado?"
  F-->>T: status: trabalhando
  F-->>T: artefato: parecer + decisão
```

## Quando usar
- O agente especialista pertence a outro time, outra linguagem ou outro fornecedor.
- O especialista precisa de autonomia (vários passos, perguntas de volta) e não cabe numa tool.
- Você quer escalar e implantar os agentes de forma independente.

## Quando NÃO usar
- Os agentes vivem no mesmo processo e no mesmo time: subagentes locais são mais simples,
  mais rápidos e mais fáceis de testar.
- A capacidade é uma função determinística: exponha como tool (ou MCP), não como agente.
- Você não tem como autenticar e auditar o agente remoto.

## Como medir
- **Latência de ponta a ponta** comparada à versão com subagente local.
- **Taxa de falha** de rede e de tarefas que não terminam (timeouts).
- **Qualidade da delegação**: o pedido enviado ao remoto tinha o contexto necessário? Casos de eval
  que dependem de informação que só o chamador tem mostram isso.
- **Custo**: o agente remoto também consome tokens, cobrados de alguém.

## Erro comum
Usar A2A para "parecer arquitetura de microsserviços" dentro de um único time. Cada salto de
rede adiciona latência e um modo de falha. Outro erro: confiar no conteúdo devolvido por um
agente externo como se fosse instrução: trate-o como entrada não confiável.

## Links oficiais
- Protocolo A2A: https://a2a-protocol.org/
- ADK, introdução ao A2A: https://adk.dev/a2a/intro/
- ADK, expor um agente: https://adk.dev/a2a/quickstart-exposing/
- ADK, consumir um agente: https://adk.dev/a2a/quickstart-consuming/
