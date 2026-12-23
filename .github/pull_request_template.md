## O que este PR muda
<!-- Projeto novo, versão nova de um projeto, conceito, guia de decisão ou correção. -->

## Qual decisão de arquitetura ele ensina
<!-- Ex.: "quando vale trocar RAG básico por híbrido". Link para conceitos/ e decisoes/. -->

## Quando NÃO usar
<!-- O cenário em que esta escolha é a errada. Obrigatório. -->

## Resultado dos evals
<!-- Cole a tabela de `python -m comum.evals projetos/<NN-nome>`.
     Diga com qual MODELO rodou. Sem modelo real, escreva "a medir" e o comando. Não invente números. -->

| métrica | antes | depois |
|---|---|---|
| acerto | | |
| tokens médios | | |
| latência p95 | | |

## Custo
<!-- Tokens e chamadas a mais por pergunta, e quanto isso custa no volume esperado. -->

## Checklist
- [ ] `pytest` passa sem chave de API
- [ ] `python scripts/validar.py` sem erros
- [ ] `python scripts/gerar_indice.py` rodado e commitado
- [ ] Código repetido foi para `comum/`; conceitos novos foram para `conceitos/`
- [ ] Nenhuma chave, dado pessoal ou dado real de cliente
