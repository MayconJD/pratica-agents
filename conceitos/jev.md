# Jev (modelo de decisão)

## O que é
Jev é um **modelo de decisão** da TypeSafe AI. Ele não gera texto: recebe uma entrada e perguntas
tipadas e devolve **probabilidades**. Os tipos de pergunta na interface de classificadores do
ADK são: `Choice` (qual de N rótulos), `Binary` (probabilidade de uma afirmação ser verdadeira) e
`Score` (posição numa escala). Segundo a TypeSafe, a resposta sai numa única passada, sem gerar
texto, o que tende a ser mais rápido e barato que pedir a um LLM.

No ADK 2.x ele aparece como `TypesafeClassifier`, uma integração **experimental** (lê
`TYPESAFE_API_KEY`), e pode virar um `ClassifierNode` que define a rota de um `Workflow`.

Jev **complementa** o RAG, não o substitui: ele não responde a pergunta do usuário, ele decide.
Usos com RAG: **filtrar** trechos irrelevantes, **rotear** a pergunta para a fonte certa e
**checar se há evidência suficiente** antes de deixar o LLM responder.

## Analogia
O árbitro de vídeo: não joga a partida nem narra o lance, só decide "foi pênalti?", com um grau de
certeza. Quem joga continua sendo o time (o LLM e o RAG).

## Diagrama
```mermaid
flowchart LR
  Q[Pergunta] --> B[Busca RAG]
  B --> J{Decisor<br/>Jev ou reranker}
  J -- P(evidência) alta --> M((LLM responde))
  J -- P(evidência) baixa --> N[Não está nos documentos]
```

## Quando usar
- Você precisa de uma **decisão com probabilidade**, e não de texto: rota, gate, nota.
- O custo de responder sem evidência é alto (saúde, jurídico, financeiro).
- Você quer um limiar ajustável ("só responde acima de 0,7"), medido no seu conjunto.

## Quando NÃO usar
- Sem chave ou em ambiente sem rede: use um **reranker comum** ou um classificador local na mesma
  interface (projeto 09 faz isso).
- Quando a integração experimental não é aceitável em produção.
- Se um critério determinístico resolve (o RAG não achou nada).

## Como medir
- **Calibração**: quando o decisor diz 80%, ele acerta cerca de 80%? Agrupe por faixa de
  probabilidade e compare com o acerto real no seu conjunto.
- **Taxa de recusa correta e indevida** com cada limiar (curva de troca).
- Compare com a alternativa barata (reranker + limiar) no mesmo eval, em acerto, custo e latência.

## Erro comum
Tratar a probabilidade como verdade calibrada sem conferir. Estudos independentes apontam que
modelos de decisão não vêm necessariamente calibrados para o seu domínio. Calibre e escolha o
limiar com seus dados.

## Links oficiais
- ADK, classificador TypeSafe Jev: https://adk.dev/agents/models/classifiers/typesafe-jev/
- ADK, classificadores: https://adk.dev/agents/models/classifiers/
- TypeSafe: https://typesafe.ai
