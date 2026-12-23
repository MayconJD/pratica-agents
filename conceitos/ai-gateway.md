# AI gateway

## O que é
Um AI gateway é uma camada entre seus agentes e os provedores de modelo. Ele centraliza
**autenticação** (as chaves ficam nele, não em cada serviço), **rotas** (qual modelo atende qual
pedido), **limites** (de taxa e de orçamento por time), **cache** (respostas repetidas não pagam de
novo) e **logs** (quem chamou o quê, com que custo). Também faz *fallback*: se um provedor cai,
tenta outro.

Pode ser um serviço (LiteLLM Proxy, gateways de nuvem) ou, em pequena escala, uma função de
roteamento no próprio código, como faz `comum/modelo.py` ao ler `MODELO` do `.env`.

## Analogia
A recepção de um prédio comercial: confere crachá, diz em que andar ir, barra quem já entrou
demais no dia e anota tudo no livro. Os andares não precisam ter cada um sua portaria.

## Diagrama
```mermaid
flowchart LR
  A1[Agente 1] --> G[Gateway]
  A2[Agente 2] --> G
  G --> C{Cache?}
  C -- hit --> R[Resposta]
  C -- miss --> RT{Rota}
  RT -- simples --> M1[Modelo barato]
  RT -- difícil --> M2[Modelo forte]
  RT -- falha --> FB[Fallback]
  G --> L[(Logs e custo)]
```

## Quando usar
- Vários agentes ou times usando LLMs, e alguém precisa responder "quanto gastamos e com quê".
- Você quer trocar de provedor sem mudar código de agente.
- Há pedidos com dificuldades muito diferentes, e um modelo barato resolve boa parte.

## Quando NÃO usar
- Um único agente, um único modelo, baixo volume: o gateway vira mais um serviço para manter.
- Quando a latência extra do salto de rede não cabe no orçamento (meça antes).
- Cache de respostas em dados pessoais ou que mudam a cada minuto.

## Como medir
- **Custo por pedido** antes e depois do roteamento, no mesmo conjunto de evals.
- **Qualidade por rota**: o acerto dos pedidos mandados ao modelo barato caiu?
- **Taxa de cache hit** e economia correspondente.
- **Latência adicionada** pelo gateway (p95).
- **Disponibilidade** com fallback contra sem fallback, simulando falha de um provedor.

## Erro comum
Rotear por palpite ("perguntas curtas vão ao modelo barato") sem medir a qualidade por rota.
Outro erro: cache por texto exato, que quase nunca acerta, ou cache semântico frouxo, que devolve
a resposta de outra pergunta parecida.

## Links oficiais
- ADK, roteamento de modelos: https://adk.dev/agents/models/routing/
- ADK, fallback de modelos: https://adk.dev/agents/models/fallback/
- ADK, LiteLLM: https://adk.dev/agents/models/litellm/
- LiteLLM Proxy: https://docs.litellm.ai/docs/simple_proxy
