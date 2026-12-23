"""Modelo de projeto. Copie a pasta, renomeie para NN-nome e troque o que for diferente.

Contrato com comum/evals.py: `VERSOES` mapeia nome -> fábrica que devolve
`async def executor(texto) -> Resultado`. A primeira versão é a linha de base.
"""

from google.adk import Agent

from comum.executar import executar_async
from comum.modelo import obter_modelo

INSTRUCAO = "Responda em português, em até 3 frases."


def criar_simples() -> Agent:
    return Agent(name="simples", model=obter_modelo(), instruction=INSTRUCAO)


def _executor(fabrica):
    def criar():
        agente = fabrica()
        return lambda texto: executar_async(agente, texto)

    return criar


VERSOES = {"simples": _executor(criar_simples)}
root_agent = criar_simples()
