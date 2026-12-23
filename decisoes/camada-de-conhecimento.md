# Que camada de conhecimento?

> Opções: nenhuma, [CAG](../conceitos/cag.md), [RAG](../conceitos/rag-basico.md),
> [KAG](../conceitos/kag.md), [text-to-SQL](../conceitos/text-to-sql.md) ou combinação
> ([RAG agêntico](../conceitos/rag-agentico.md)). Projetos: 01, 06, 07, 10, 11, 12.

## Árvore de decisão
```mermaid
flowchart TB
  A{O modelo já sabe<br/>e o dado é público e estável?} -- sim --> N[Nenhuma camada]
  A -- não --> B{Dados estruturados<br/>e perguntas com contas?}
  B -- sim --> SQL[Text-to-SQL]
  B -- não --> C{Cabe no contexto com folga<br/>e muda pouco?}
  C -- sim --> CAG[CAG + cache]
  C -- não --> D{Perguntas dependem de<br/>relações e regras?}
  D -- sim --> KAG[KAG / GraphRAG]
  D -- não --> RAG[RAG]
  SQL --> E{Há mais de um tipo<br/>de pergunta e fonte?}
  CAG --> E
  KAG --> E
  RAG --> E
  E -- sim --> AG[Combinação com roteador]
  E -- não --> FIM[Uma camada]
```

## Cenários
| Volume | Frequência de mudança | Relações | Latência | Rastreabilidade | Escolha |
|---|---|---|---|---|---|
| 12 perguntas de FAQ | mensal | não | baixa | baixa | nenhuma ou CAG |
| manual de 80 páginas | trimestral | não | média | média | CAG |
| 5 mil documentos | diária | não | média | alta (citar fonte) | RAG |
| normas com remissões e exceções | anual | sim | alta tolerada | alta (auditoria) | KAG ou GraphRAG |
| vendas em banco | contínua | tabelas | baixa | alta (mostrar SQL) | text-to-SQL |
| perguntas mistas sobre tudo isso | variada | variada | média | alta | combinação com roteador |

## Critérios mensuráveis
| Critério | Como medir | Leitura |
|---|---|---|
| Volume | tokens do material inteiro | cabe com folga na janela? |
| Mudança | atualizações por semana | cada mudança invalida cache ou índice |
| Relações | % de casos do eval com vários saltos | se baixa, grafo não se paga |
| Latência | p95 aceitável pelo usuário | CAG quente é rápido; KAG é lento |
| Rastreabilidade | a resposta precisa citar trecho ou SQL? | RAG e SQL citam fácil |

**Ponto de partida** (não é regra universal): CAG é candidato quando o material ocupa até cerca
de um quarto da janela do modelo e muda menos de uma vez por dia; acima disso, compare com RAG
medindo acerto e custo por pergunta certa.

## Perguntas para o `/study-guide`
- Quantos tokens tem todo o seu material, e com que frequência ele muda?
- Que fração das suas perguntas é uma conta sobre números?
- Quem vai auditar a resposta, e o que essa pessoa precisa ver?
