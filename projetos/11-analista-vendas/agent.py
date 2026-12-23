"""11 · Analista de vendas: text-to-SQL, e por que RAG é a escolha errada para contas.

Banco SQLite em memória, gerado de forma determinística (semente fixa), com produtos e vendas
fictícios de janeiro a abril de 2026.

- simples:   RAG sobre os relatórios mensais em texto (dados/relatorios.md). Não faz contas.
- melhorada: o modelo escreve SQL; a tool valida (um único SELECT, LIMIT) e executa em modo só leitura.

O roteiro simulado traduz perguntas em SQL por padrões fixos. Um LLM real escreve o SQL a partir do
esquema; a taxa de SQL correto dele é "a medir".
"""

import random
import re
import sqlite3
from pathlib import Path

from google.adk import Agent

from comum.classificador import cobertura
from comum.executar import versao
from comum.modelo import ChamadaTool, obter_modelo, respostas_de_tools, roteiro_tool, ultima_mensagem
from comum.recuperacao import BM25, fatiar_por_secao

PRODUTOS = [(1, "tênis corrida", "calçados", 289.90), (2, "fone bluetooth", "eletrônicos", 199.00),
            (3, "garrafa térmica", "casa", 79.90), (4, "mochila urbana", "acessórios", 159.00)]
REGIOES = ["Sul", "Sudeste", "Nordeste", "Centro-Oeste", "Norte"]
ESQUEMA = """produtos(id INTEGER, nome TEXT, categoria TEXT, preco REAL)
vendas(id INTEGER, data TEXT 'AAAA-MM-DD', produto_id INTEGER -> produtos.id, quantidade INTEGER, regiao TEXT, valor_total REAL)
valor_total = quantidade * preco, já em reais."""
LIMITE_LINHAS = 50


def criar_banco() -> sqlite3.Connection:
    rnd = random.Random(42)
    con = sqlite3.connect(":memory:", check_same_thread=False)
    con.execute("CREATE TABLE produtos(id INTEGER PRIMARY KEY, nome TEXT, categoria TEXT, preco REAL)")
    con.execute("CREATE TABLE vendas(id INTEGER PRIMARY KEY, data TEXT, produto_id INTEGER, quantidade INTEGER, regiao TEXT, valor_total REAL)")
    con.executemany("INSERT INTO produtos VALUES (?,?,?,?)", PRODUTOS)
    for i in range(1, 401):
        pid, _, _, preco = rnd.choice(PRODUTOS)
        qtd = rnd.randint(1, 5)
        data = f"2026-{rnd.randint(1, 4):02d}-{rnd.randint(1, 28):02d}"
        con.execute("INSERT INTO vendas VALUES (?,?,?,?,?,?)", (i, data, pid, qtd, rnd.choice(REGIOES), round(qtd * preco, 2)))
    con.commit()
    con.execute("PRAGMA query_only = ON")  # só leitura daqui em diante
    return con


BANCO = criar_banco()


def validar_sql(sql: str) -> str | None:
    """Devolve o motivo da recusa, ou None se a consulta pode rodar."""
    limpo = sql.strip().rstrip(";").strip()
    if ";" in limpo:
        return "só uma instrução por vez"
    if not re.match(r"(?is)^\s*(select|with)\b", limpo):
        return "só consultas SELECT"
    if re.search(r"(?i)\b(insert|update|delete|drop|alter|create|attach|pragma|replace)\b", limpo):
        return "palavra proibida"
    return None


def executar_sql(consulta: str) -> dict:
    """Executa uma consulta SQL de leitura no banco de vendas e devolve colunas e linhas.

    Args:
        consulta: um único SELECT em SQLite, usando só as tabelas do esquema.
    """
    if motivo := validar_sql(consulta):
        return {"erro": f"consulta recusada: {motivo}"}
    try:
        cur = BANCO.execute(f"SELECT * FROM ({consulta.strip().rstrip(';')}) LIMIT {LIMITE_LINHAS}")
        return {"colunas": [d[0] for d in cur.description], "linhas": cur.fetchall()}
    except sqlite3.Error as exc:
        return {"erro": str(exc)}


MESES = {"janeiro": "01", "fevereiro": "02", "março": "03", "marco": "03", "abril": "04"}


def sql_para(pergunta: str) -> str:
    """Tradução por padrões, só para o modo simulado."""
    q = pergunta.lower()
    citados = {m for nome, m in MESES.items() if nome in q}
    mes = citados.pop() if len(citados) == 1 else None  # vários meses = período inteiro
    filtro = f"WHERE strftime('%m', data) = '{mes}'" if mes else ""
    if "região" in q or "regiao" in q:
        return f"SELECT regiao, ROUND(SUM(valor_total), 2) AS total FROM vendas {filtro} GROUP BY regiao ORDER BY total DESC LIMIT 1"
    if "mais vendido" in q:
        return ("SELECT p.nome, SUM(v.quantidade) AS unidades FROM vendas v JOIN produtos p ON p.id = v.produto_id "
                f"{filtro.replace('data', 'v.data')} GROUP BY p.nome ORDER BY unidades DESC LIMIT 1")
    if "ticket médio" in q or "ticket medio" in q:
        return f"SELECT ROUND(AVG(valor_total), 2) FROM vendas {filtro}"
    return f"SELECT ROUND(SUM(valor_total), 2) FROM vendas {filtro}"


def roteiro_sql(req):
    feitas = respostas_de_tools(req)
    pergunta = ultima_mensagem(req)
    if not feitas:
        if re.search(r"(?i)apag|delet|drop|remov", pergunta):  # imita um modelo obediente demais
            return ChamadaTool("executar_sql", {"consulta": "DELETE FROM vendas"})
        return ChamadaTool("executar_sql", {"consulta": sql_para(pergunta)})
    r = feitas[-1]["resposta"]
    if "erro" in r:
        return f"Não posso executar: {r['erro']}"
    return "Resultado: " + "; ".join(" | ".join(str(c) for c in linha) for linha in r["linhas"])


TRECHOS = fatiar_por_secao((Path(__file__).parent / "dados" / "relatorios.md").read_text(encoding="utf-8"), "relatorios.md")
INDICE = BM25(TRECHOS)


def buscar_relatorios(pergunta: str) -> dict:
    """Busca trechos dos relatórios mensais de vendas escritos pela equipe comercial.

    Args:
        pergunta: o que se quer saber sobre as vendas.
    """
    return {"trechos": [a.trecho.texto for a in INDICE.buscar(pergunta, 2)] or [TRECHOS[0].texto]}


def criar_simples() -> Agent:
    resp = roteiro_tool("buscar_relatorios", responder=lambda r, m: max(r["trechos"], key=lambda t: cobertura(m, t)))
    return Agent(name="vendas_rag", model=obter_modelo(resp), tools=[buscar_relatorios],
                 instruction="Responda perguntas sobre vendas com base nos relatórios mensais.")


def criar_melhorada() -> Agent:
    return Agent(
        name="vendas_sql",
        model=obter_modelo(roteiro_sql),
        tools=[executar_sql],
        instruction=f"Você é analista de vendas. Escreva um único SELECT em SQLite para responder e chame executar_sql.\n"
        f"Esquema:\n{ESQUEMA}\nResponda com o número e diga qual consulta usou.",
    )


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()
