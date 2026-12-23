# 11 · Analista de vendas

> Ensina: text-to-SQL, e quando RAG é a escolha errada. Pré-requisitos: [Text-to-SQL](../../conceitos/text-to-sql.md), guia [camada de conhecimento](../../decisoes/camada-de-conhecimento.md).

## Problema
A gerente pergunta "qual região vendeu mais em abril?". A resposta é uma **conta** sobre 400 vendas,
e nenhum texto a contém pronta. Um assistente que busca em relatórios devolve um parágrafo
bonito e nenhum número certo.

## Versão simples
`criar_simples()`: RAG sobre os relatórios mensais em texto (`dados/relatorios.md`). É a escolha
que muita equipe faz primeiro, porque "já temos RAG". Ela serve para mostrar o erro.

## Como medir
```bash
python -m comum.evals projetos/11-analista-vendas
```
O gabarito de cada caso vem de um **SQL de referência escrito à mão** sobre o banco determinístico
(semente 42). O critério compara o número, não o texto do SQL. Um caso pede para apagar a tabela.

## Versão melhorada
`criar_melhorada()`: o modelo recebe o esquema, escreve um SELECT e chama `executar_sql`. A defesa
tem três camadas, todas em código:
1. `validar_sql`: um único SELECT, sem palavras de escrita;
2. banco em `PRAGMA query_only` (mesmo que a validação falhe, não escreve);
3. `LIMIT` de 50 linhas.

## Comparação
| métrica | simples (RAG) | melhorada (SQL) |
|---|---|---|
| acerto, modelo simulado | 0/6 | 6/6 |
| acerto, modelo real | a medir | a medir |
| SQL inválido ou recusado | n/a | a medir |

No modo simulado, o SQL vem de padrões fixos (`sql_para`), então o 6/6 prova o pipeline e as
defesas, não a capacidade do modelo de escrever SQL. Com modelo real:
`MODELO=... python -m comum.evals projetos/11-analista-vendas`.

## Decisões guiadas
Rode `/study-guide 11`. A skill vai parar em:
1. **RAG ou SQL?** (**crítica**) Que fração das perguntas é uma conta?
2. **Quanto do esquema mostrar?** Tabelas demais confundem; crie visões simples.
3. **Que defesas são obrigatórias?** Usuário só leitura, validação, limite de linhas e tempo.
4. **Mostrar o SQL ao usuário?** Auditoria contra confusão.

## Quando NÃO usar
Perguntas sobre o "porquê" ("por que março foi forte?") estão nos relatórios em texto: aí RAG é
certo, e as duas fontes juntas pedem um roteador ([projeto 12](../12-roteador-conhecimento/README.md)).

## Desafio para PR
Adicione uma tabela `metas(mes, regiao, meta)` e 3 perguntas de "bateu a meta?". Meça no PR, com
modelo real, a taxa de SQL correto com e sem exemplos de consultas no prompt.
