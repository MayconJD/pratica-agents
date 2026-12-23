# 07 · Busca em documentos

> Ensina: RAG básico, chunking, recall. Pré-requisitos: [RAG básico](../../conceitos/rag-basico.md), guia [qual RAG](../../decisoes/qual-rag.md).

## Problema
Os colaboradores da empresa fictícia Nimbus perguntam sobre férias, reembolso e benefícios. As
respostas estão em cinco políticas internas que mudam algumas vezes por ano. O assistente precisa
achar o trecho certo e **citar a fonte**, para a pessoa conferir.

## Versão simples
`VERSOES["simples"]`: chunking fixo de 40 palavras, sem sobreposição, busca vetorial local
(`comum/recuperacao.py`). Frases importantes podem ser cortadas ao meio.

## Como medir
Meça a busca **separada** da resposta:
```bash
python projetos/07-busca-documentos/agent.py        # recall@3 e MRR por estratégia de chunking
python -m comum.evals projetos/07-busca-documentos  # resposta final com fonte
```
`dados/consultas.json` traz 12 perguntas com a **evidência** que precisa aparecer inteira num dos
3 trechos recuperados. Se a frase foi cortada, conta como falha.

## Versão melhorada
`VERSOES["melhorada"]`: um trecho por seção do Markdown, com o título do documento como
cabeçalho. Cada trecho é uma ideia completa e sabe de qual política veio.

## Comparação
Busca, medida com `EMBEDDINGS=hash` (lexical, local), k=3:

| chunking | recall@3 | MRR |
|---|---|---|
| fixo 40 palavras | 0,83 | 0,74 |
| fixo 40 + sobreposição 10 | 0,83 | 0,83 |
| por seção | 0,92 | 0,83 |

Com embeddings semânticos: `EMBEDDINGS=sentence-transformers python projetos/07-busca-documentos/agent.py`
(a medir). Resposta final com modelo real: a medir, com `MODELO=... python -m comum.evals projetos/07-busca-documentos`.

## Decisões guiadas
Rode `/study-guide 07`. A skill vai parar em:
1. **RAG ou CAG?** (**crítica**) O acervo cabe no contexto? Compare com o [projeto 06](../06-manual-produto/README.md).
2. **Como fatiar?** Por tamanho, por seção ou por frase; o que os seus documentos têm de estrutura?
3. **Quantos trechos (k)?** Recall sobe com k, custo e ruído também.
4. **Quando reindexar?** Quem avisa que uma política mudou?

## Quando NÃO usar
Se as perguntas forem contas ("quanto gastei em viagens no trimestre?"), a resposta está num banco,
não num texto: veja [text-to-SQL](../../conceitos/text-to-sql.md). Se o acervo é pequeno e estável, CAG é mais simples.

## Desafio para PR
Adicione um documento com uma tabela (ex.: limites de hospedagem por cidade) e 4 consultas sobre
ela. Compare no PR o recall do chunking por seção com um chunking que mantém a tabela inteira.
