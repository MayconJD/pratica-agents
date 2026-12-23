# Text-to-SQL

## O que é
Text-to-SQL é o agente traduzir uma pergunta em linguagem natural para uma consulta SQL,
executá-la no banco e responder com o resultado. O modelo recebe o **esquema** (tabelas,
colunas, significado de cada uma, exemplos de valores), gera o SQL, uma tool executa com
permissão **só de leitura**, e o modelo explica o número.

É a escolha certa quando a resposta é uma **conta** sobre dados estruturados: somas, médias,
rankings, filtros por período. RAG não faz contas: ele recupera trechos de texto, e um total de
vendas não está escrito em trecho nenhum.

## Analogia
Pedir a um analista que consulte a planilha, em vez de pedir a alguém que leia todos os relatórios
antigos e "chute" o total do trimestre.

## Diagrama
```mermaid
flowchart LR
  Q[Pergunta] --> M((LLM))
  ES[Esquema + exemplos] --> M
  M --> SQL[SQL gerado]
  SQL --> V{Validação<br/>só SELECT, limites}
  V -- ok --> DB[(Banco<br/>só leitura)]
  V -- recusa --> M
  DB --> RS[Resultado] --> M --> R[Resposta com o número]
```

## Quando usar
- Dados tabulares e perguntas com agregação, filtro, ordenação, comparação entre períodos.
- A fonte da verdade é o banco e precisa estar atualizada a cada pergunta.
- Você quer mostrar a consulta usada, para auditoria.

## Quando NÃO usar
- A informação está em texto livre (contratos, e-mails): use RAG.
- Esquemas enormes e confusos sem documentação: o modelo erra junções. Crie visões
  simplificadas primeiro.
- Usuário que não pode ver certos dados: sem controle de acesso no banco, o SQL vaza.

## Como medir
- **Acerto por execução**: compare o **resultado** do SQL gerado com o de um SQL de referência,
  não o texto do SQL (consultas diferentes podem estar certas).
- **Taxa de SQL inválido** e de consultas bloqueadas pela validação.
- **Acerto contra RAG** nas mesmas perguntas numéricas, para justificar a escolha.

## Erro comum
Dar ao agente uma conexão com permissão de escrita e confiar no prompt "só faça SELECT". A defesa
é em camadas: usuário do banco só de leitura, validação do SQL em código (um único SELECT,
sem `;` extra), limite de linhas e tempo. Outro erro: esquema sem descrição das colunas, e o
modelo supõe que `valor` já tem desconto.

## Links oficiais
- ADK, MCP Toolbox para bancos de dados: https://adk.dev/integrations/mcp-toolbox-for-databases/
- Spider (benchmark de text-to-SQL): https://yale-lily.github.io/spider
- SQLite, consultas: https://www.sqlite.org/lang_select.html
