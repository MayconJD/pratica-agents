"""15 · Um contra vários: a mesma tarefa com 1 agente e com N agentes, medida no mesmo eval.

Tarefa: responder pedidos de orçamento corporativo da Loja Aurora (fictícia), que pedem preço com
desconto por volume, prazo de entrega por cidade e se dá para gravar o logo.

- um_agente:      1 agente com as 3 tools, chamadas na mesma volta.
- varios_agentes: 3 especialistas em paralelo (um por tool, contexto próprio) + 1 sintetizador.

`decidir()` aplica o guia decisoes/um-ou-varios-agentes.md aos números medidos.
"""

import json
import re

from google.adk import Agent, Workflow
from google.adk.workflow import JoinNode

from comum.executar import versao
from comum.modelo import ChamadaTool, obter_modelo, respostas_de_tools, ultima_mensagem

PRECOS = {"garrafa térmica": 79.90, "tênis corrida": 289.90, "fone bluetooth": 199.00}
PRAZOS = {"Sudeste": 3, "Sul": 4, "Centro-Oeste": 5, "Nordeste": 7, "Norte": 10}
CIDADES = {"são paulo": "Sudeste", "rio de janeiro": "Sudeste", "curitiba": "Sul", "porto alegre": "Sul",
           "brasília": "Centro-Oeste", "recife": "Nordeste", "salvador": "Nordeste", "manaus": "Norte"}
GRAVACAO = {"garrafa térmica": "gravação a laser, + R$ 8,00 por unidade"}


def calcular_preco(produto: str, quantidade: int) -> dict:
    """Preço total com desconto por volume: 10% a partir de 50 unidades, 15% a partir de 100.

    Args:
        produto: nome do produto no catálogo.
        quantidade: número de unidades.
    """
    unit = PRECOS.get(produto)
    if unit is None:
        return {"erro": f"produto fora do catálogo: {produto}"}
    desconto = 0.15 if quantidade >= 100 else 0.10 if quantidade >= 50 else 0.0
    return {"total": round(unit * quantidade * (1 - desconto), 2), "desconto": desconto}


def calcular_prazo(cidade: str) -> dict:
    """Prazo de entrega em dias úteis para uma cidade.

    Args:
        cidade: nome da cidade de entrega.
    """
    regiao = CIDADES.get(cidade.lower())
    return {"dias_uteis": PRAZOS[regiao], "regiao": regiao} if regiao else {"erro": f"cidade não atendida: {cidade}"}


def consultar_personalizacao(produto: str) -> dict:
    """Diz se o produto aceita gravação de logo e quanto custa.

    Args:
        produto: nome do produto no catálogo.
    """
    return {"aceita": produto in GRAVACAO, "detalhe": GRAVACAO.get(produto, "não aceita gravação")}


def extrair(pedido: str) -> dict:
    q = pedido.lower()
    produto = next((p for p in PRECOS if p.split()[0] in q), "garrafa térmica")
    qtd = re.search(r"(\d+)\s*(?:unidades|garrafas|tênis|fones|un)", q)
    cidade = next((c for c in CIDADES if c in q), "são paulo")
    return {"produto": produto, "quantidade": int(qtd.group(1)) if qtd else 1, "cidade": cidade}


def redigir(r: dict) -> str:
    preco, prazo, pers = r.get("calcular_preco", {}), r.get("calcular_prazo", {}), r.get("consultar_personalizacao", {})
    return (f"Orçamento: total R$ {preco.get('total')} (desconto {int(preco.get('desconto', 0) * 100)}%). "
            f"Entrega em {prazo.get('dias_uteis')} dias úteis. Logo: {pers.get('detalhe')}.")


def roteiro_unico(req):
    feitas = respostas_de_tools(req)
    if not feitas:
        d = extrair(ultima_mensagem(req))
        return [ChamadaTool("calcular_preco", {"produto": d["produto"], "quantidade": d["quantidade"]}),
                ChamadaTool("calcular_prazo", {"cidade": d["cidade"]}),
                ChamadaTool("consultar_personalizacao", {"produto": d["produto"]})]
    return redigir({f["nome"]: f["resposta"] for f in feitas})


def criar_um_agente() -> Agent:
    return Agent(name="orcamentista", model=obter_modelo(roteiro_unico), instruction="Monte o orçamento usando as 3 tools.",
                 tools=[calcular_preco, calcular_prazo, consultar_personalizacao])


def _especialista(tool, campos: list[str]) -> Agent:
    def roteiro(req):
        feitas = respostas_de_tools(req)
        if not feitas:
            d = extrair(ultima_mensagem(req))
            return ChamadaTool(tool.__name__, {c: d[c] for c in campos})
        return json.dumps({tool.__name__: feitas[-1]["resposta"]}, ensure_ascii=False)

    return Agent(name=f"esp_{tool.__name__}", model=obter_modelo(roteiro), tools=[tool],
                 instruction=f"Você só cuida de {tool.__name__}. Responda em JSON.")


def _roteiro_sintese(req):
    partes = json.loads(ultima_mensagem(req))
    juntos = {}
    for valor in partes.values():
        juntos.update(json.loads(valor) if isinstance(valor, str) else valor)
    return redigir(juntos)


def criar_varios() -> Workflow:
    especialistas = (
        _especialista(calcular_preco, ["produto", "quantidade"]),
        _especialista(calcular_prazo, ["cidade"]),
        _especialista(consultar_personalizacao, ["produto"]),
    )
    sintese = Agent(name="sintetizador", model=obter_modelo(_roteiro_sintese), instruction="Una as partes num orçamento.")
    return Workflow(name="equipe_orcamento", edges=[("START", especialistas, JoinNode(name="junta"), sintese)])


VERSOES = {"um_agente": versao(criar_um_agente), "varios_agentes": versao(criar_varios)}
root_agent = criar_um_agente()


def decidir(resumos: dict, ganho_minimo: float = 0.05) -> str:
    """Guia 'um ou vários': mantém a divisão só se o acerto subir pelo menos `ganho_minimo` (ponto de partida)."""
    um, varios = resumos["um_agente"], resumos["varios_agentes"]
    ganho = varios["acerto"] - um["acerto"]
    razao = varios["tokens_medios"] / max(1, um["tokens_medios"])
    if ganho >= ganho_minimo:
        return f"vários agentes: +{ganho:.0%} de acerto por {razao:.1f}x tokens. Confira se vale o custo."
    return f"um agente: ganho de acerto {ganho:+.0%} não justifica {razao:.1f}x tokens."
