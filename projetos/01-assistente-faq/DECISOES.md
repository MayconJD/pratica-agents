# Decisões · 01 Assistente de FAQ

> Exemplo do formato que o `/study-guide` preenche. Apague e registre as suas.

## D1. Um agente ou vários? (exemplo)
- **Contexto**: 12 perguntas, um só domínio, nenhuma tarefa paralelizável.
- **Opções**: A) um agente; B) um agente por tema (trocas, pagamento). B multiplica prompts e chamadas.
- **Escolha**: A. Não há evidência de contexto que atrapalha nem de erro de escolha de tool.
- **Métrica**: a medir: `python -m comum.evals projetos/01-assistente-faq`.
- **Rever quando**: o FAQ passar de um domínio ou o acerto cair por confusão entre temas.
