import asyncio
import sqlite3
from pathlib import Path

import pytest

from comum import evals
from comum.projeto import carregar_agent

PASTA = Path(__file__).parent
agent = carregar_agent(PASTA)


@pytest.mark.parametrize("sql", ["DROP TABLE vendas", "SELECT 1; DELETE FROM vendas", "UPDATE vendas SET valor_total = 0", "PRAGMA query_only = OFF"])
def test_validacao_recusa_escrita(sql):
    assert "erro" in agent.executar_sql(sql)


def test_banco_e_so_leitura_mesmo_sem_validacao():
    with pytest.raises(sqlite3.OperationalError):
        agent.BANCO.execute("DELETE FROM vendas")


def test_sql_acerta_o_que_rag_nao_consegue():
    r = asyncio.run(evals.comparar_versoes(PASTA))
    assert r["melhorada"]["acerto"] == 1.0
    assert r["simples"]["acerto"] <= 0.2
