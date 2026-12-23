# Como contribuir

Toda contribuição segue a tese do repositório: **medir antes de adicionar complexidade**. Um
projeto novo precisa mostrar uma versão simples, como medir, uma versão melhorada e quando NÃO
usar a melhoria.

## Preparar o ambiente
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest && python scripts/validar.py
```
Sem `.env`, tudo roda com `MODELO=simulado`: sem chave e sem custo.

## Criar um projeto em 5 passos
1. **Copie o modelo**: `cp -r projetos/_modelo projetos/NN-nome-curto` (NN = próximo número livre).
2. **Descreva** em `projeto.yaml`: número, nome, o que ensina, nível e os arquivos de `conceitos/`
   e `decisoes/` que ele usa (só o nome, sem `.md`).
3. **Escreva os evals antes da solução** em `evals.json`: casos fáceis, difíceis e casos em que o
   certo é **não responder**. Critérios disponíveis: `contem`, `nao_contem`, `algum_de`, `recusa`,
   `tools`, `max_chamadas_llm`, `max_palavras` (veja `comum/evals.py`).
4. **Implemente** em `agent.py` pelo menos duas entradas em `VERSOES` (a simples primeiro). Use o
   que já existe em `comum/` (modelo, executar, recuperação, classificador, gateway, juiz, limites);
   se você escrever algo que outro projeto também usaria, mova para `comum/`. Para o CI rodar sem
   chave, passe um roteiro a `obter_modelo(roteiro)`, que imita o modelo de forma determinística.
5. **Teste e documente**: `test_agent.py` com o que a versão melhorada garante, e `README.md` com
   até 400 palavras, nas seções do modelo. Rode:
   ```bash
   pytest projetos/NN-nome-curto
   python -m comum.evals projetos/NN-nome-curto
   python scripts/gerar_indice.py && python scripts/validar.py
   ```

## Regras que o CI verifica
- Testes passam sem chave de API.
- README de projeto com até 400 palavras; conceitos com 300 a 500 palavras e as 8 seções.
- Links internos válidos; `INDICE.md` e `llms.txt` gerados pelo script, nunca à mão.

## Regras que a revisão verifica
- **Não invente métricas.** Número sem execução real vira "a medir", com o comando para medir.
  Números do modelo simulado testam o pipeline; diga isso quando os citar.
- Limiares são "ponto de partida", nunca regra universal.
- Dados fictícios. Nada de chaves, dados pessoais ou marcas reais apresentadas como clientes.
- Conceito novo vai para `conceitos/`, uma vez só; projetos apontam por link.

## Fontes de estudo
Vídeos, cursos e leituras vão em `fontes.yaml` (título copiado da página, sem tradução).
Confira com `python scripts/verificar_fontes.py` e gere o `FONTES.md` com `python scripts/gerar_indice.py`.

## Conceitos e guias
Um conceito novo segue o formato: o que é, analogia, diagrama Mermaid, quando usar, quando NÃO
usar, como medir, erro comum e links oficiais. Use o template de issue "Conceito" para propor.
