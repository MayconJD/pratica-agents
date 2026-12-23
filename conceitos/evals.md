# Evals

## O que é
Evals são testes para sistemas não determinísticos. Um conjunto de **casos** (entrada e o que se
espera) passa pelo agente, e **critérios** dizem se cada resposta passou. Critérios podem ser
**objetivos** (contém o número certo, chamou a tool certa, recusou quando devia, ficou abaixo de N
chamadas) ou **subjetivos**, avaliados por um **juiz LLM** com uma rubrica.

Neste repositório, cada projeto tem um `evals.json` e `python -m comum.evals <projeto>` roda todas
as versões e imprime uma tabela comparativa. O ADK também tem um módulo de avaliação próprio.

## Analogia
A prova do professor que já sabe o gabarito. Sem prova, todo aluno "foi bem". Com uma prova que
só tem perguntas fáceis, também.

## Diagrama
```mermaid
flowchart LR
  C[Casos<br/>evals.json] --> A1[Versão A]
  C --> A2[Versão B]
  A1 --> CR{Critérios<br/>objetivos + juiz}
  A2 --> CR
  CR --> T[Tabela:<br/>acerto, custo,<br/>latência, falhas]
  T --> D[Decisão]
```

## Quando usar
Antes de qualquer mudança de arquitetura: é a linha de base. Depois, a cada mudança de prompt,
modelo, tool ou camada de conhecimento. Casos que falharam em produção viram casos novos.

## Quando NÃO usar
Juiz LLM onde um critério objetivo resolve: é mais caro, mais lento e tem vieses. Também não vale
um eval com 3 casos para decidir entre versões que diferem 2%: a diferença é ruído.

## Como medir
- **Acerto** por versão, e por tipo de caso (fáceis, difíceis, fora do escopo).
- **Concordância do juiz com humanos**: rotule à mão uma amostra e compare.
- **Vieses do juiz**: posição (prefere a primeira resposta), verbosidade (prefere a mais longa) e
  autopreferência (prefere o próprio modelo). Troque a ordem e use `MODELO_JUIZ` diferente.
- **Estabilidade**: rode duas vezes; se o acerto muda muito, aumente os casos.

## Erro comum
Escrever evals depois da solução, com casos que a solução já acerta. O conjunto precisa ter
casos difíceis e casos em que o certo é **não responder**. Outro erro: medir só acerto e ignorar
custo e latência, e então "melhorar" o agente triplicando a conta.

## Links oficiais
- ADK, avaliação: https://adk.dev/evaluate/
- ADK, critérios de avaliação: https://adk.dev/evaluate/criteria/
- Judging LLM-as-a-Judge (vieses do juiz): https://arxiv.org/abs/2306.05685
