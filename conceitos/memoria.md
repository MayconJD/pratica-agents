# Memória

## O que é
Memória é o que o agente lembra além da mensagem atual. No ADK há três camadas distintas:
- **Sessão**: o histórico de eventos de uma conversa (curto prazo).
- **Estado** (`session.state`): dados estruturados da conversa ou do usuário, como nível,
  preferências, progresso. Chaves com prefixo `user:` valem para todas as sessões do usuário;
  `app:` para o app inteiro; `temp:` só para a execução atual.
- **Memória de longo prazo** (`MemoryService`): conhecimento extraído de sessões passadas e
  buscado quando relevante ("da última vez você teve dificuldade com frações").

## Analogia
Um professor particular. A sessão é a aula de hoje; o estado é a ficha do aluno (série, nota,
próximo tópico); a memória de longo prazo é o caderno onde ele anotou o que funcionou com o
aluno nos últimos meses.

## Diagrama
```mermaid
flowchart TB
  U[Mensagem] --> A((Agente))
  S[Sessão<br/>histórico de hoje] --> A
  E[Estado<br/>user:nivel, user:topicos] --> A
  A --> E
  A --> R[Resposta]
  S -- fim da sessão --> MS[(Memória de longo prazo)]
  MS -- busca por relevância --> A
```

## Quando usar
- A experiência melhora com continuidade: tutor, assistente pessoal, suporte recorrente.
- Há dados que o usuário não deveria repetir a cada conversa.
- Use **estado** para fatos estruturados e conhecidos; **memória** para o que é difuso e só
  às vezes relevante.

## Quando NÃO usar
- Atendimentos independentes e anônimos: memória vira risco de privacidade sem benefício.
- Para guardar o que deveria estar num banco do sistema (pedidos, saldo): a fonte da verdade
  é o sistema, consultado por tool.
- Sem política de retenção e de esquecimento (LGPD: o usuário pode pedir exclusão).

## Como medir
- Evals de **várias sessões**: o caso só passa se o agente usar algo dito antes.
- **Precisão da memória recuperada**: o que veio da memória era relevante para a pergunta?
- **Crescimento de tokens** por conversa com e sem memória.
- **Erros por memória velha**: casos em que a preferência mudou e o agente usou a antiga.

## Erro comum
Jogar o histórico inteiro de todas as sessões no prompt e chamar isso de memória. O custo cresce
sem limite e a informação útil se perde. Outro erro: guardar tudo sem decidir o que vale lembrar,
nem quando esquecer.

## Links oficiais
- ADK, sessões, estado e memória: https://adk.dev/sessions/
- ADK, estado: https://adk.dev/sessions/state/
- ADK, memória: https://adk.dev/sessions/memory/
