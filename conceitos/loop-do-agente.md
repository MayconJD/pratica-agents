# Loop do agente

## O que é
Um agente é um LLM dentro de um laço: ele **planeja** o próximo passo, **age** chamando uma tool,
**observa** o resultado e **reavalia** se já pode responder. O laço termina quando o modelo responde
sem pedir tool ou quando bate o **limite de passos**. Sem esse limite, um erro de tool pode virar
uma conta alta e uma resposta que nunca chega.

No ADK, o `Agent` (LlmAgent) roda esse laço sozinho: cada `function_call` do modelo vira uma
execução de tool, e a resposta volta para o contexto da próxima chamada.

## Analogia
Um técnico consertando uma máquina: olha o painel, testa uma hipótese, lê o resultado, decide o
próximo teste. Um bom técnico também sabe a hora de parar e chamar o fabricante.

## Diagrama
```mermaid
flowchart LR
  P[Planeja] --> A[Age: chama tool]
  A --> O[Observa resultado]
  O --> R{Reavalia}
  R -- falta informação --> P
  R -- pronto --> F[Responde]
  R -- passos >= limite --> L[Para e explica]
```

## Quando usar
- O caminho até a resposta depende do que as tools devolvem (pesquisa, depuração, consulta a sistemas).
- O número de passos varia de pergunta para pergunta.
- Você aceita mais latência e custo em troca de flexibilidade.

## Quando NÃO usar
- O caminho é sempre o mesmo: use um workflow fixo (veja [workflow ou autônomo](../decisoes/workflow-ou-autonomo.md)).
- Uma única chamada ao LLM resolve: o laço só adiciona custo.
- A ação é irreversível e não há confirmação humana (veja [humano no loop](humano-no-loop.md)).

## Como medir
- **Passos por tarefa** (média e p95): quantas chamadas ao LLM cada pergunta consumiu.
- **Taxa de término pelo limite**: perguntas que pararam por estourar passos, não por concluir.
- **Tools certas**: a tool esperada foi chamada? O critério `tools` do `evals.json` verifica.
- **Custo por tarefa**: tokens somados de todas as voltas, não só da última.

Rode `python -m comum.evals projetos/02-pesquisador-ferramentas` e compare `chamadas_llm_medias`.

## Erro comum
Medir só a resposta final. Um agente pode acertar depois de 9 voltas desnecessárias, e a conta
chega igual. Olhe o trace: voltas repetidas com a mesma tool e os mesmos argumentos indicam que a
descrição da tool ou a instrução está ambígua. Outro erro é não definir limite de passos, ou
definir um limite e não tratar o caso de estourá-lo com uma resposta honesta.

## Links oficiais
- ADK, agentes LLM: https://adk.dev/agents/llm-agents/
- ADK, function tools: https://adk.dev/tools-custom/function-tools/
- ReAct (artigo que popularizou o padrão): https://arxiv.org/abs/2210.03629
