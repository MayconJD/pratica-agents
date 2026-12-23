# 12 · Roteador de conhecimento

> Ensina: RAG agêntico, escolher entre SQL, RAG, CAG e KAG. Pré-requisitos: [RAG agêntico](../../conceitos/rag-agentico.md), [Jev](../../conceitos/jev.md), projetos 06, 07, 10 e 11.

## Problema
Um assistente interno recebe de tudo: vendas (conta em banco), políticas de RH (texto), manual da
cafeteira (cabe no contexto) e normas do laboratório (relações e exceções). Cada pergunta tem uma
fonte certa, e a fonte errada produz uma resposta errada e convincente.

## Versão simples
`criar_simples()`: um agente roteador (LLM) com os 4 especialistas como `sub_agents`. Ele lê a
pergunta e a descrição de cada especialista e transfere a conversa.

## Como medir
```bash
python -m comum.evals projetos/12-roteador-conhecimento
pytest projetos/12-roteador-conhecimento -k rotas
```
`evals.json` tem 2 perguntas por fonte. O id do caso diz a rota esperada (`sql-`, `rag-`, `cag-`,
`kag-`), e o teste confere o acerto de rota do classificador caso a caso.

## Versão melhorada
`criar_melhorada()`: `Workflow` com um `ClassifierNode` (`Choice` entre 4 rotas) na entrada. A rota
sai do classificador, sem chamada ao LLM: o Jev, com `TYPESAFE_API_KEY`, ou o classificador local.

## Comparação
| métrica | simples (roteador LLM) | melhorada (classificador) |
|---|---|---|
| acerto | a medir | a medir |
| chamadas ao LLM por pergunta | 2,75 (testado) | 1,75 (testado) |
| tokens médios | a medir | a medir |

As chamadas vêm do teste simulado e dependem só da arquitetura. Os tokens simulados também
mostram o efeito de a transferência reenviar a transcrição, mas o valor real é "a medir". O ADK
avisa: transferir entre agentes sem `context_cache_config` troca o prefixo e quebra o cache.
Sobre `AgentTool`: ele roda o especialista num runner interno, e os tokens desse especialista não
aparecem nos eventos do agente principal. Se usar, meça por outro caminho.

## Decisões guiadas
Rode `/study-guide 12`. A skill vai parar em:
1. **Você precisa mesmo de várias fontes?** (**crítica**) Conte as perguntas por tipo no seu eval.
2. **Roteador LLM ou classificador?** Compare acerto de rota, custo e latência.
3. **O que fazer com a pergunta que cruza fontes?** Rota múltipla, ou decompor em sub-perguntas.
4. **Como descrever cada rota?** A descrição é o critério; diga também para que ela não serve.

## Quando NÃO usar
Com uma fonte só, roteador é custo puro. Fontes pequenas e estáveis cabem juntas:
CAG único basta.

## Desafio para PR
Adicione 6 perguntas ambíguas (ex.: "quanto gastamos com reembolso de viagem em março?", que
cruza SQL e política). Meça no PR o acerto de rota das duas versões e proponha o tratamento.
