# Custo de inferência

## O que é
Custo de inferência é o que você paga para o modelo processar cada pedido. Em APIs, ele é cobrado
por **tokens de entrada** (prompt, histórico, documentos, descrições de tools) e **tokens de saída**
(a resposta), com preços diferentes; a saída costuma custar mais. Num agente, o custo de uma
pergunta é a soma de **todas** as voltas do laço, e cada volta reenvia o contexto acumulado.

O **cache de prompt** reduz esse custo: quando o começo do prompt se repete (instrução fixa, manual,
FAQ), o provedor cobra menos pelos tokens já vistos (*cache hit*). Se o começo muda, é *cache miss*
e paga-se o preço cheio.

## Analogia
Táxi com taxímetro: paga pela distância (tokens) e cada volta no quarteirão (passo do agente)
conta. O cache é a tarifa de integração: o trecho repetido sai mais barato, desde que seja igual.

## Diagrama
```mermaid
flowchart LR
  P[Prompt] --> F[Prefixo fixo<br/>instrução, manual]
  P --> V[Parte variável<br/>pergunta, histórico]
  F -- igual ao anterior --> H[Cache hit<br/>preço reduzido]
  F -- mudou --> MI[Cache miss<br/>preço cheio]
  V --> C[Preço cheio]
  H --> T[Custo total]
  MI --> T
  C --> T
  S[Saída] --> T
```

## Quando usar
Pense em custo desde a linha de base: ele decide entre arquiteturas que empatam em qualidade, como
contexto inteiro no prompt contra busca, um agente contra vários, modelo forte contra roteamento.

## Quando NÃO usar
Não otimize custo antes de ter qualidade aceitável medida. Cortar tokens de um agente que erra é
economizar no lugar errado. Também não compare custo entre versões com conjuntos de perguntas
diferentes.

## Como medir
- Tokens de entrada e saída por pergunta, somados em todas as chamadas (o `Resultado` do
  `comum/executar.py` já soma).
- Preço do seu provedor em `.env` (`PRECO_ENTRADA_USD_MTOK`, `PRECO_SAIDA_USD_MTOK`); sem isso, o
  custo aparece como "a medir".
- Taxa de cache hit, lida nos metadados de uso da resposta (`cached_content_token_count` no Gemini).
- Custo por pergunta **certa**: custo total dividido pelos acertos. É a métrica que decide.

## Erro comum
Olhar só o preço por token do modelo. Um modelo mais barato que precisa de 3 voltas a mais, ou
que erra e gera retrabalho humano, sai mais caro. Outro erro: colocar a data e hora no início do
prompt e destruir o cache em toda chamada. O que varia vai no fim.

## Links oficiais
- ADK, cache de contexto: https://adk.dev/context/caching/
- ADK, compactação de contexto: https://adk.dev/context/compaction/
- Gemini API, preços: https://ai.google.dev/gemini-api/docs/pricing
