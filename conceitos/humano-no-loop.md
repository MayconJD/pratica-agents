# Humano no loop

## O que é
Humano no loop é um ponto do fluxo em que o agente **para e espera** uma pessoa: aprovar uma
ação, escolher entre opções, corrigir um dado ou assumir o atendimento. O agente prepara a
decisão (resumo, opções, risco), a pessoa decide, e o fluxo continua de onde parou.

No ADK 2.x há dois mecanismos: a **confirmação de tool** (`require_confirmation`), que pausa
antes de executar uma tool sensível, e a **entrada humana em workflows**, que pausa um nó do
grafo até a resposta chegar, mesmo que isso leve horas.

## Analogia
O caixa eletrônico que pede a senha antes do saque, e o gerente que precisa assinar acima de
certo valor. O sistema faz quase tudo sozinho; o humano entra onde o erro é caro.

## Diagrama
```mermaid
flowchart LR
  A[Agente prepara ação] --> R{Risco alto?}
  R -- não --> E[Executa]
  R -- sim --> H[Pausa: pede aprovação]
  H -- aprova --> E
  H -- rejeita --> C[Cancela e explica]
  H -- corrige --> A
```

## Quando usar
- Ações irreversíveis ou caras: pagamento, envio externo, exclusão, mudança de contrato.
- Baixa confiança do agente: classificador ou juiz indica dúvida, ou não há evidência suficiente.
- Exigência legal ou de auditoria (quem aprovou o quê).

## Quando NÃO usar
- Em toda ação: pessoas aprovam sem ler depois da vigésima confirmação, e a proteção vira teatro.
- Quando o volume torna a fila humana o gargalo: aí o problema é melhorar a automação ou o
  critério de escalonamento.

## Como medir
- **Taxa de escalonamento**: fração de casos que pararam no humano.
- **Taxa de reversão**: quantas propostas o humano rejeitou ou corrigiu. Muito baixa sugere que
  a etapa é desnecessária; muito alta, que o agente não está pronto.
- **Tempo de espera** na fila humana.
- **Incidentes evitados**: casos de eval com ação perigosa que foram barrados.

## Erro comum
Pedir aprovação sem dar contexto ("Confirmar? s/n"). A pessoa precisa ver o que será feito, por
quê, com quais dados e o que acontece se recusar. Outro erro é a confirmação existir só no
prompt ("pergunte antes de pagar"): ela precisa ser imposta em código, na tool.

## Links oficiais
- ADK, confirmação de tools: https://adk.dev/tools-custom/confirmation/
- ADK, entrada humana em workflows: https://adk.dev/graphs/human-input/
- ADK, escolha do usuário: https://adk.dev/human-input/user-choice/
