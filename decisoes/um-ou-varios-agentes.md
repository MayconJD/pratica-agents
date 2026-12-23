# Um agente ou vários?

> Regra de partida: **comece com um**. Divida só com evidência medida.
> Conceito: [Sistemas multiagentes](../conceitos/multiagentes.md). Projetos: 01, 15, 16, 17.

## Árvore de decisão
```mermaid
flowchart TB
  A[Um agente resolve no eval?] -- sim, com custo ok --> FIM1[Fique com um]
  A -- não --> B{Por que falha?}
  B -- tarefas independentes e latência importa --> P[Paralelo + síntese]
  B -- instruções de domínios se atrapalham --> E[Especialistas com contexto próprio]
  B -- erra a escolha entre muitas tools --> T{Dá para reduzir ou agrupar tools?}
  T -- sim --> FIM2[Um agente, menos tools]
  T -- não --> E
  B -- precisa de permissões distintas --> PE[Agentes separados por permissão]
  B -- falta conhecimento ou prompt ruim --> FIM3[Arrume isso antes; multiagente não resolve]
  P --> M[Meça os 4 números no mesmo eval]
  E --> M
  PE --> M
  M --> D{Ganho de qualidade justifica o custo?}
  D -- sim --> FIM4[Mantenha a divisão]
  D -- não --> FIM1
```

## Cenários
| Cenário | Sinal medido | Escolha | Por quê |
|---|---|---|---|
| FAQ de um domínio | acerto alto com 1 agente | 1 agente | nada a dividir |
| Pesquisa com 5 subtemas independentes | latência alta, subtemas sem dependência | paralelo + síntese | ganho de latência; custo sobe |
| Suporte com 30 tools | acerto de escolha de tool cai com o número de tools | especialistas por grupo de tools | contexto menor por agente |
| Agente lê e-mail e também paga boleto | risco de injeção levar a pagamento | separar por permissão | o leitor de conteúdo não confiável não pode pagar |
| Resposta ruim por falta de dado | recall baixo | 1 agente + camada de conhecimento | dividir não traz o dado |

## Critérios mensuráveis
Rode **o mesmo `evals.json`** nas duas versões (`python -m comum.evals projetos/15-um-contra-varios`)
e compare:

| Métrica | Como ler |
|---|---|
| Acerto | ganho precisa ser maior que a variação entre duas rodadas da mesma versão |
| Tokens por tarefa | multiagente costuma multiplicar; veja quantas vezes |
| Latência p50 e p95 | paralelo pode reduzir p50 e piorar p95 (espera o mais lento) |
| Taxa de falha | cada agente e cada passagem é um ponto de falha novo |

**Ponto de partida** (não é regra universal): mantenha a divisão se o acerto subir pelo menos
5 pontos percentuais **e** o custo por resposta certa não piorar mais que o valor que esse acerto
traz ao seu negócio. Ajuste os dois números ao seu caso.

## Perguntas para o `/study-guide`
- Quais casos do seu eval falham hoje, e por qual motivo do diagrama?
- Se você dividir, que informação um agente precisa passar ao outro, e o que se perde nesse resumo?
- Quanto vale, em reais, um ponto percentual de acerto no seu cenário?
