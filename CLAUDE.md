# CLAUDE.md — estudos-llm

Repositório open source (pt-BR, MIT) que ensina a arquitetar agentes de IA com Google ADK 2.x
em 20 projetos, guiado pela skill `/study-guide`. Tese: medir antes de adicionar complexidade.

## Como trabalhar (economia de tokens)
1. Uma fase por vez. Ao terminar: atualize `PLANO.md` e pare. Em "próximo", leia só
   `CLAUDE.md`, `PLANO.md` e os arquivos da fase.
2. Cada conceito é escrito uma vez, em `conceitos/`. Projetos só apontam por link.
3. Código repetido vai para `comum/`. Projeto contém só o que é diferente.
4. Índices, tabelas e PDF são gerados por `scripts/`, nunca à mão.
5. Não reler arquivo recém-escrito, não colar código no chat, não usar subagentes.
6. Docs externas: consultar `llms.txt` e abrir só a página necessária. Nunca `llms-full.txt`.
7. Testes: mostrar só erros. 2 tentativas sem sucesso → parar e explicar.
8. Resposta final de cada fase: até 5 linhas.

## Stack
- Python 3.11+, ADK 2.x com versão fixada (API de Workflow em grafo; não usar exemplos 1.x).
  Confirmar API em https://adk.dev antes de codar.
- Modelo via `.env` (Gemini, DeepSeek, Claude...). Nenhuma chave no código.
- Testes com modelo simulado: CI roda sem chave e sem custo.
- Preferir opções locais e gratuitas (ex.: banco vetorial local).

## Estrutura
- `conceitos/` um .md por conceito (300–500 palavras; formato fixo, ver PLANO.md)
- `decisoes/` guias "quando usar o quê" (Mermaid + tabela + critérios mensuráveis)
- `comum/` config, modelo, métricas, tracing, evals
- `projetos/NN-nome/` projeto.yaml, README.md (≤400 palavras), agent.py, evals.json, test_*.py
- `projetos/_modelo/` ponto de partida de todo projeto novo
- `scripts/` gerar_indice.py (INDICE, FONTES, llms.txt), validar.py, gerar_pdf.py, verificar_fontes.py
- `fontes.yaml` vídeos/cursos/leituras curados; nunca incluir link sem verificar
- `.claude/skills/study-guide/SKILL.md` (≤150 linhas; lê conceitos sob demanda)

## Regras de conteúdo
- Nunca inventar métrica. Sem execução com modelo real: escrever "a medir" + comando.
- Limiares numéricos são "ponto de partida", nunca regra universal.
- Jev é opcional; sempre oferecer reranker comum como alternativa.
- Projeto 20 justifica também o que NÃO foi usado.
- Skill discorda com dados quando a escolha é ruim; não aprova para agradar.

## Pronto quando
Testes passam sem chave, `scripts/validar.py` sem erros, `guia-completo.pdf` abre completo.
