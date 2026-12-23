# KAG (Knowledge Augmented Generation)

## O que é
KAG combina um **grafo de conhecimento** com **raciocínio lógico** guiado. Em vez de só buscar a
vizinhança de uma entidade, como no [GraphRAG](graphrag.md), o KAG decompõe a pergunta em passos
lógicos (encontrar, filtrar, comparar, contar, deduzir) e executa cada passo sobre o grafo e
sobre os trechos de texto ligados a ele. O resultado é uma resposta com uma **cadeia de
raciocínio rastreável**: quais fatos e regras levaram a ela.

O framework de referência é o KAG da OpenSPG, pensado para domínios profissionais (jurídico,
médico, normas técnicas), onde precisão e rastreabilidade importam mais que fluência.

## Analogia
Um parecer jurídico: não basta achar os artigos relevantes; é preciso encadear "o artigo 5 se
aplica porque X; o 12 cria exceção se Y; Y não ocorre; logo...". Cada passo pode ser conferido.

## Diagrama
```mermaid
flowchart TB
  Q[Pergunta] --> PL[Planejador lógico]
  PL --> S1[Passo 1: encontrar entidade]
  PL --> S2[Passo 2: seguir relação]
  PL --> S3[Passo 3: aplicar regra]
  S1 --> G[(Grafo + trechos)]
  S2 --> G
  S3 --> G
  G --> C[Cadeia de evidências]
  C --> M((LLM)) --> R[Resposta + justificativa]
```

## Quando usar
- Domínios com **regras** e **exceções** (normas, contratos, protocolos clínicos).
- Perguntas que exigem combinar condições ("posso fazer X se Y e não Z?").
- Quando a justificativa precisa ser auditada, não só a resposta.

## Quando NÃO usar
- Perguntas factuais diretas: o custo de modelar o domínio não se paga.
- Domínios sem estrutura estável, ou sem gente para manter o esquema do grafo.
- Como primeira solução: comece com RAG, meça, e só suba quando as falhas forem de raciocínio
  sobre relações, não de busca.

## Como medir
- Separe nos evals as perguntas com **condições combinadas** e compare com RAG híbrido.
- **Fidelidade da justificativa**: cada passo citado existe no grafo ou no texto? Verifique numa
  amostra, à mão.
- **Custo de manutenção**: horas para atualizar o grafo quando uma norma muda.
- **Latência**: planejamento e passos lógicos somam chamadas.

## Erro comum
Confundir KAG com "RAG + grafo". O ganho vem do raciocínio estruturado e das regras explícitas,
não do grafo sozinho. Sem regras modeladas, você paga a complexidade e recebe um GraphRAG mais
lento. Outro erro: esquema de grafo genérico demais, que não representa as exceções do domínio.

## Links oficiais
- KAG (OpenSPG): https://github.com/OpenSPG/KAG
- Artigo do KAG: https://arxiv.org/abs/2409.13731
- Veja também [GraphRAG](graphrag.md) e [RAG agêntico](rag-agentico.md).
