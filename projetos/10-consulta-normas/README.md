# 10 · Consulta a normas

> Ensina: KAG e GraphRAG. Pré-requisitos: [GraphRAG](../../conceitos/graphrag.md), [KAG](../../conceitos/kag.md), [RAG híbrido](../../conceitos/rag-hibrido.md).

## Problema
As normas internas de um laboratório fictício (NIL-01 a NIL-06) se **citam**, se **revogam** e
criam **exceções**. "Um técnico T2 pode trabalhar sozinho com solventes às 19h?" exige juntar três
normas e checar uma condição. Um trecho isolado erra, e aqui erro é risco químico.

## Versão simples
`VERSOES["simples"]`: RAG híbrido, top-2 trechos. Não sabe que a NIL-03 foi revogada, nem que a
NIL-02 depende do EPI da NIL-01.

## Como medir
```bash
python -m comum.evals projetos/10-consulta-normas
```
`evals.json` tem 6 casos: um factual, um de vários saltos (citação), um de vigência (revogação) e
três de permissão com exceção e condição de horário.

## Versões melhoradas
- `graphrag`: parte dos trechos e anda no grafo (`dados/normas.json`): segue citações, troca a norma
  revogada pela que a revogou e inclui exceções.
- `melhorada` (KAG): GraphRAG + passos lógicos explícitos: a regra se aplica? há exceção? a condição
  vale? A tool devolve a **conclusão e a cadeia** (`kag()["cadeia"]`), auditável passo a passo.

## Comparação
| métrica | simples | graphrag | melhorada (KAG) |
|---|---|---|---|
| acerto (modelo simulado) | 3/6 | 5/6 | 6/6 |
| acerto (modelo real) | a medir | a medir | a medir |
| custo de manutenção | baixo | grafo | grafo + regras |

As evidências são reais; o uso que o modelo faz delas foi imitado. Com modelo real: `MODELO=... python -m comum.evals projetos/10-consulta-normas`.
O GraphRAG erra por raciocínio: a condição "até as 18h" fica com o modelo.

## Decisões guiadas
Rode `/study-guide 10`. A skill vai parar em:
1. **Suas perguntas dependem de relações?** (**crítica**) Conte quantos casos do eval têm vários saltos.
2. **Quem mantém o grafo?** Extração por LLM (revisão obrigatória) ou cadastro manual pelo dono das normas.
3. **Regras em código ou em LLM planejador?** Código é auditável e rígido; LLM é flexível e precisa de eval.
4. **O que mostrar ao usuário?** Só a conclusão, ou a cadeia de evidências.

## Quando NÃO usar
Textos independentes, sem remissões nem exceções: RAG híbrido basta.
Se as relações já estão num banco, consulte o banco ([text-to-SQL](../../conceitos/text-to-sql.md)).

## Desafio para PR
Adicione a NIL-07, que revoga a exceção da NIL-06 para sábados, e 3 casos de eval. Mostre no PR
quantas linhas de regra mudaram e se o GraphRAG ainda acerta sem elas.
