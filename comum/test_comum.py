"""Testes da base compartilhada. Rodam sem chave (MODELO=simulado)."""

import asyncio

from google.adk import Agent

from comum import evals, recuperacao, tracing
from comum.executar import executar
from comum.metricas import Resultado, agregar
from comum.modelo import ChamadaTool, ModeloSimulado, respostas_de_tools


def somar(a: int, b: int) -> dict:
    """Soma dois números."""
    return {"total": a + b}


def roteiro_tool(req):
    if not respostas_de_tools(req):
        return ChamadaTool("somar", {"a": 2, "b": 3})
    return f"O total é {respostas_de_tools(req)[-1]['resposta']['total']}"


def test_agente_simulado_chama_tool_e_mede():
    agente = Agent(name="calc", model=ModeloSimulado(roteiro=roteiro_tool), tools=[somar])
    res = executar(agente, "quanto é 2+3?")
    assert res.texto == "O total é 5"
    assert res.tools == ["somar"]
    assert res.chamadas_llm == 2 and res.tokens_entrada > 0


def test_avaliar_criterios():
    res = Resultado(texto="Não encontrei isso nos documentos.", chamadas_llm=1)
    assert evals.avaliar(res, {"recusa": True, "max_chamadas_llm": 2}) == []
    assert evals.avaliar(res, {"contem": ["prazo"]}) == ["faltou 'prazo'"]


def test_rodar_casos_e_tabela():
    async def executor(texto):
        return Resultado(texto=texto.upper())

    avs = asyncio.run(evals.rodar_casos(executor, [{"id": "a", "entrada": "ola", "criterios": {"contem": ["OLA"]}}]))
    tabela = evals.tabela_comparativa({"v1": evals.resumo(avs)})
    assert avs[0].passou and "| acerto | 1.000 |" in tabela and "a medir" in tabela


def test_agregar_sem_preco_e_a_medir():
    assert agregar([Resultado(latencia_s=1.0)])["custo_total_usd"] is None


def test_busca_lexical_vetorial_hibrida():
    docs = [
        recuperacao.Trecho("a", "Prazo de troca é de 7 dias corridos", "trocas.md"),
        recuperacao.Trecho("b", "Frete grátis acima de 200 reais", "frete.md"),
    ]
    consulta = [{"pergunta": "qual o prazo para troca?", "relevantes": ["a"]}]
    for buscador in (
        recuperacao.BM25(docs),
        recuperacao.IndiceVetorial(docs, recuperacao.embedding_hash),
        recuperacao.Hibrido([recuperacao.BM25(docs), recuperacao.IndiceVetorial(docs, recuperacao.embedding_hash)]),
    ):
        assert recuperacao.avaliar_busca(buscador, consulta, k=1)["recall@1"] == 1.0


def test_fatiar_com_sobreposicao():
    trechos = recuperacao.fatiar(" ".join(str(i) for i in range(100)), "x", tamanho=40, sobreposicao=10)
    assert len(trechos) == 3 and trechos[1].texto.startswith("30")


def test_tracing_grava_span(tmp_path, monkeypatch):
    monkeypatch.setenv("PASTA_TRACES", str(tmp_path))
    with tracing.span("externo"):
        with tracing.span("interno"):
            pass
    spans = tracing.ler()
    assert [s["nome"] for s in spans] == ["interno", "externo"]
    assert spans[0]["pai"] == spans[1]["span"]
