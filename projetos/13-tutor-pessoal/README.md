# 13 · Tutor pessoal

> Ensina: memória, sessão e estado. Pré-requisitos: [Memória](../../conceitos/memoria.md), [Engenharia de contexto](../../conceitos/engenharia-de-contexto.md).

## Problema
Um tutor de matemática que esquece tudo a cada aula pergunta de novo o que o aluno errou, repete
exemplos e ignora como ele aprende melhor. Um tutor que lembra tudo, misturado no prompt, fica caro
e confuso. O desafio é lembrar **o que importa, no formato certo**.

## Versão simples
`criar_simples()`: tutor sem tools nem memória. Cada sessão começa do zero.

## Como medir
```bash
python -m comum.evals projetos/13-tutor-pessoal
```
Cada caso tem várias sessões do mesmo aluno, separadas por `---` na entrada. O critério olha só a
resposta da última sessão, que só acerta se o tutor lembrar algo das anteriores.

## Versão melhorada
`criar_melhorada()`, com três camadas, cada uma para um tipo de lembrança:
| camada | onde | exemplo |
|---|---|---|
| estado `user:` | `tool_context.state["user:erros"]` | frações: 2 erros |
| estado `user:` na instrução | `user:preferencia` | exemplos com futebol |
| memória de longo prazo | `load_memory` + `add_session_to_memory` | "o exemplo da escada" |

Fatos estruturados e conhecidos vão para o **estado**, pequeno e sempre presente. Conversa livre
vai para a **memória**, buscada só quando a pergunta pede.

## Comparação
| métrica | simples | melhorada |
|---|---|---|
| acerto (modelo simulado) | 0/4 | 4/4 |
| acerto (modelo real) | a medir | a medir |
| tokens por sessão | a medir | a medir |

No simulado, o modelo usa as tools por padrões fixos. O que está testado de verdade é a
persistência: estado `user:` entre sessões e a busca na memória (`InMemoryMemoryService`, por
palavras). Em produção, troque por um serviço de memória persistente e semântico.

## Decisões guiadas
Rode `/study-guide 13`. A skill vai parar em:
1. **Estado ou memória?** (**crítica**) O dado é estruturado e sempre útil, ou difuso e às vezes útil?
2. **O que vale lembrar?** Liste o que muda a próxima aula; o resto é custo.
3. **Quando esquecer?** Preferência que mudou, pedido de exclusão (LGPD), retenção.
4. **Quem é o usuário?** Sem identificação confiável, memória mistura alunos.

## Quando NÃO usar
Atendimentos anônimos e independentes: memória vira risco sem benefício. Dados que o sistema já
guarda (notas oficiais, matrícula) se consultam por tool, não se copiam para a memória.

## Desafio para PR
Faça o tutor esquecer: uma tool `esquecer(topico)` e um caso de eval em que a preferência muda
("agora prefiro exemplos com música"). Mostre no PR que a resposta usa a preferência nova.
