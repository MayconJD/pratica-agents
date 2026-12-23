# 09 · "Não está nos documentos"

> Ensina: Jev + RAG, saber não responder. Pré-requisitos: [Jev](../../conceitos/jev.md), [RAG básico](../../conceitos/rag-basico.md), [projeto 07](../07-busca-documentos/README.md).

## Problema
A busca **sempre** devolve algo, mesmo quando a resposta não existe no acervo. Perguntado sobre
estacionamento, o assistente de RH acha um trecho qualquer sobre a empresa e responde com
confiança. No RH, isso vira reclamação trabalhista.

## Versão simples
`criar_simples()`: workflow `recuperar → responder`. Responde a tudo.

## Como medir
```bash
python -m comum.evals projetos/09-nao-esta-nos-documentos
pytest projetos/09-nao-esta-nos-documentos -k curva
```
`evals.json` tem 4 perguntas que o acervo responde e 4 que ele não responde (`recusa: true`).
`curva_limiar()` mostra, para cada limiar, as recusas corretas e as indevidas.

## Versão melhorada
`criar_melhorada()`: um `ClassifierNode` (interface de classificadores do ADK 2.x) entre a busca e o
LLM faz uma pergunta `Binary`: "os trechos bastam?". Abaixo do limiar, o fluxo recusa **sem chamar
o LLM**. O decisor é o Jev (`TYPESAFE_API_KEY`, integração experimental) ou, sem chave, o
`ClassificadorLocal` de `comum/classificador.py`, que funciona como um reranker comum com limiar.

## Comparação
Gate com `ClassificadorLocal`, medido sobre os 8 casos (não usa LLM, então o número é real):

| limiar | recusa correta | recusa indevida |
|---|---|---|
| 0,3 | 0,75 | 0,00 |
| 0,4 a 0,6 | 1,00 | 0,00 |
| 0,7 | 1,00 | 0,50 |

Acerto da resposta final e comparação com o Jev: a medir, com `MODELO` e `TYPESAFE_API_KEY` no
`.env` e o comando acima. Com 8 casos, a curva é ilustrativa; para escolher o limiar de verdade,
use dezenas de casos de cada tipo.

## Decisões guiadas
Rode `/study-guide 09`. A skill vai parar em:
1. **O que custa mais: recusar indevidamente ou responder sem base?** (**crítica**) Isso define o limiar.
2. **Jev ou reranker + limiar?** Compare calibração, custo e latência no mesmo conjunto.
3. **O que fazer ao recusar?** Encaminhar a um humano, sugerir perguntas próximas, registrar a lacuna.
4. **As probabilidades estão calibradas?** Agrupe por faixa e confira o acerto real.

## Quando NÃO usar
Se a recusa errada custa pouco e o volume é baixo, uma instrução de recusa no prompt pode bastar
(meça). Não use o gate como desculpa para não ampliar o acervo: as recusas são a lista do que falta.

## Desafio para PR
Registre cada recusa num arquivo de lacunas e escreva um script que agrupa as perguntas recusadas
por tema. Traga no PR os 3 temas mais frequentes e um documento novo para o maior deles.
