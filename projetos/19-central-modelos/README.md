# 19 · Central de modelos

> Ensina: AI gateway, roteamento e custo. Pré-requisitos: [AI gateway](../../conceitos/ai-gateway.md), [Custo de inferência](../../conceitos/custo-inferencia.md).

## Problema
A Loja Aurora (fictícia) manda todas as perguntas ao modelo mais caro, "por segurança". A maioria
é simples ("o frete é grátis?") e um modelo barato acerta. Quando o provedor cai, o atendimento
para. E ninguém sabe dizer quanto cada pergunta custou.

## Versão simples
`criar_simples()`: tudo vai para o modelo forte (`MODELO_FORTE` no `.env`).

## Como medir
```bash
python -m comum.evals projetos/19-central-modelos
pytest projetos/19-central-modelos
```
4 perguntas simples e 2 compostas. O log do gateway (`gateway.log`) registra rota, tokens, custo,
cache e erro de cada chamada. É dele que saem os números.

## Versão melhorada
`criar_melhorada()`: o agente usa `comum.gateway.Gateway` como `model`. Para o agente, é só um
modelo; por dentro, ele faz:
- **rota**: um classificador local manda perguntas simples ao barato e compostas ao forte;
- **cache**: a mesma pergunta não paga duas vezes (desligado quando há tools);
- **fallback**: se o barato cair, o forte responde;
- **orçamento**: acima do limite, recusa em vez de gastar.

## Comparação
| métrica | tudo no forte | gateway |
|---|---|---|
| acerto (simulado) | 6/6 | 6/6 |
| rotas | 6 forte | 4 barato, 2 forte (testado) |
| custo relativo, pesos ilustrativos | 4,63 | 2,30 |
| custo real em US$ | a medir | a medir |
| acerto do modelo barato real nas simples | a medir | a medir |

Os pesos (forte = 10x barato) são **ilustrativos**, não preços. Para medir de verdade, defina
`MODELO_BARATO`, `MODELO_FORTE` e os preços no `.env`. A pergunta que decide é se o modelo
barato real acerta as simples.

## Decisões guiadas
Rode `/study-guide 19`. A skill vai parar em:
1. **Vale ter gateway?** (**crítica**) Quantos agentes e modelos você tem, e quem precisa saber o custo?
2. **Rotear por quê?** Regra, classificador ou LLM; meça o acerto **por rota**, não só o total.
3. **O que pode ir para o cache?** Nunca respostas com dados pessoais ou que dependem de tools.
4. **Fallback para qual modelo?** O que se perde em qualidade durante a queda.

## Quando NÃO usar
Um agente, um modelo e volume baixo: o gateway é mais um serviço para manter. Se o barato erra
justamente as perguntas que mais importam, a economia sai cara.

## Desafio para PR
Troque o classificador de rota pelo Jev (`obter_classificador()`) e adicione 10 perguntas simples
com sinônimos. Traga no PR o acerto por rota e o custo relativo, antes e depois.
