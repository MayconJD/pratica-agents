# Sistemas multiagentes

## O que é
Um sistema multiagente divide o trabalho entre vários agentes, cada um com instrução, tools e
contexto próprios. Os arranjos mais comuns: **coordenador** (um agente delega para especialistas),
**pipeline** (um passa o resultado ao próximo), **paralelo** (vários trabalham ao mesmo tempo e
alguém sintetiza) e **simétrico** (pares que conversam entre si, sem chefe).

No ADK 2.x, agentes viram nós de um `Workflow` em grafo, ou subagentes de um agente coordenador.

## Analogia
Uma cozinha de restaurante. Um cozinheiro só faz um jantar para quatro melhor que uma brigada: não
gasta tempo combinando. Para 200 pratos, a brigada vence, desde que o chef coordene bem.

## Diagrama
```mermaid
flowchart TB
  U[Pedido] --> C[Coordenador]
  C --> E1[Especialista A<br/>contexto próprio]
  C --> E2[Especialista B<br/>contexto próprio]
  E1 --> S[Síntese]
  E2 --> S
  S --> R[Resposta]
```

## Quando usar
Só com evidência de que um agente não basta:
- tarefas **paralelizáveis** onde a latência importa;
- **contextos que se atrapalham** (instruções de um domínio pioram o outro);
- **erros de escolha de tool** porque há tools demais num só agente;
- **permissões distintas** (quem lê dados financeiros não deve poder enviar e-mail).

## Quando NÃO usar
- Para "organizar o código": isso se resolve com funções e módulos, não com agentes.
- Quando a tarefa é sequencial e curta: cada agente extra soma chamadas, tokens e pontos de falha.
- Sem evals: você não saberá se a divisão ajudou.

## Como medir
Rode **o mesmo conjunto de evals** nas duas versões e compare quatro números: qualidade (acerto),
custo (tokens), latência (p50 e p95) e taxa de falha. Mantenha a divisão só se o ganho de
qualidade justificar o custo extra. Um ponto de partida comum: multiagente costuma gastar várias
vezes mais tokens que um agente; confirme no seu caso com `python -m comum.evals projetos/15-um-contra-varios`.

## Erro comum
Dividir antes de medir, e depois descobrir que o coordenador perde informação ao resumir para os
especialistas. Cada passagem entre agentes é uma compressão com perdas. Outro erro: especialistas
que não sabem o que os outros já fizeram e repetem trabalho.

## Links oficiais
- ADK, agentes e workflows: https://adk.dev/agents/
- ADK, workflows em grafo: https://adk.dev/graphs/
- Anthropic, sistema multiagente de pesquisa: https://www.anthropic.com/engineering/multi-agent-research-system
- Anthropic, construindo agentes eficazes: https://www.anthropic.com/engineering/building-effective-agents
