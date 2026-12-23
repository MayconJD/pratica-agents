# Engenharia de contexto

## O que é
Engenharia de contexto é decidir **o que entra na janela do modelo a cada chamada**: instrução,
exemplos, descrições de tools, histórico, memória, documentos recuperados, estado. A janela é
finita e cara, e o modelo presta menos atenção quando ela está cheia de coisa irrelevante. O
objetivo é o menor conjunto de informação que leva à resposta certa.

As técnicas: **selecionar** (buscar só o relevante), **comprimir** (resumir histórico,
compactar resultados de tools), **isolar** (dar a um subagente só o contexto da subtarefa) e
**ordenar** (o que é fixo no início, para aproveitar cache; o que é crítico perto da pergunta).

## Analogia
Preparar a mesa de uma reunião: você não imprime o arquivo inteiro da empresa, imprime as três
páginas que a decisão de hoje precisa, na ordem em que serão discutidas.

## Diagrama
```mermaid
flowchart LR
  I[Instrução fixa] --> J[Janela do modelo]
  T[Tools necessárias] --> J
  M[Memória relevante] --> J
  D[Trechos recuperados] --> J
  H[Histórico resumido] --> J
  Q[Pergunta atual] --> J
  X[Resto: fora da janela] -.-> J
```

## Quando usar
Sempre. Torna-se a principal alavanca quando a qualidade cai em conversas longas, quando há
muitas tools ou quando os documentos não cabem na janela.

## Quando NÃO usar
Não comprima o que é pequeno: resumir um histórico de 4 mensagens custa uma chamada e perde
detalhe. Não fragmente em subagentes uma tarefa que precisa do contexto inteiro para decidir.

## Como medir
- **Tokens de entrada por chamada** e como crescem ao longo da conversa.
- **Acerto em conversas longas** contra curtas, no mesmo tipo de pergunta.
- **Acerto de escolha de tool** com todas as tools expostas contra só as necessárias.
- **Teste de agulha**: o dado crítico está no contexto, mas o modelo o usou? Casos de eval que
  dependem de um detalhe no meio de um texto longo mostram isso.

## Erro comum
Achar que janela grande resolve: colocar tudo "porque cabe". Mais contexto aumenta custo e
latência e pode piorar a resposta, porque a informação certa compete com ruído. Outro erro é
deixar resultados enormes de tools (um JSON de 20 mil tokens) entrarem crus no histórico.

## Links oficiais
- ADK, contexto: https://adk.dev/context/
- ADK, compactação: https://adk.dev/context/compaction/
- Anthropic, engenharia de contexto para agentes: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
