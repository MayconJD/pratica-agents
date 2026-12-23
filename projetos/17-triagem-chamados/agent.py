"""17 · Triagem de chamados: multiagente assimétrico x simétrico, e A2A.

Chamados de um SaaS fictício (Nimbus Cloud) caem em três áreas: financeiro, técnico, comercial.

- simples (assimétrico): um coordenador lê o chamado e transfere para UM especialista. Simples e
  previsível, mas um chamado com dois problemas sai com metade resolvida.
- melhorada (simétrico): os especialistas são pares; cada um resolve a sua parte e passa a vez a
  um colega se ainda houver assunto de outra área. Resolve chamados mistos, com mais saltos e o
  risco de pingue-pongue (limitado por MAX_SALTOS).

A2A: `app_financeiro()` expõe o especialista financeiro como serviço A2A (to_a2a), e
`financeiro_remoto()` o consome com RemoteA2aAgent, como se fosse de outro time.
Rodar o serviço:  uvicorn --factory projetos.17-triagem-chamados.servidor:app  (veja README)
"""

import re

from google.adk import Agent

from comum.executar import versao
from comum.modelo import ChamadaTool, obter_modelo, ultima_mensagem

AREAS = {
    "financeiro": (r"cobra|fatura|estorno|boleto|pagamento|reembolso", "Financeiro: abri o estorno da cobrança duplicada; cai em até 5 dias úteis."),
    "tecnico": (r"trava|erro|lento|bug|não abre|caiu", "Técnico: limpe o cache do app; se continuar travando, abrimos um chamado nível 2."),
    "comercial": (r"plano|upgrade|licença|usuários|preço", "Comercial: o plano Pro inclui até 50 usuários; envio a proposta por e-mail."),
}
MAX_SALTOS = 3  # ponto de partida: evita pingue-pongue entre pares


def areas_do(texto: str) -> list[str]:
    return [a for a, (padrao, _) in AREAS.items() if re.search(padrao, texto.lower())]


def _ja_respondidas(req) -> list[str]:
    """Partes que colegas já escreveram (o ADK as injeta como 'For context: ... [agente] said: ...')."""
    vistas = []
    for c in req.contents or []:
        for p in c.parts or []:
            for _, resposta in AREAS.values():
                if p.text and resposta in p.text and resposta not in vistas:
                    vistas.append(resposta)
    return vistas


def _especialista(area: str, simetrico: bool) -> Agent:
    def roteiro(req):
        chamado = ultima_mensagem(req)
        anteriores = _ja_respondidas(req)
        minha = AREAS[area][1]
        if simetrico:
            feitas = {a for a, (_, r) in AREAS.items() if r in anteriores} | {area}
            pendentes = [a for a in areas_do(chamado) if a not in feitas]
            if pendentes and len(feitas) < MAX_SALTOS and minha not in anteriores:
                return [minha, ChamadaTool("transfer_to_agent", {"agent_name": pendentes[0]})]
        return " ".join(anteriores + [minha])

    return Agent(name=area, model=obter_modelo(roteiro), description=f"Resolve assuntos {area}s do chamado.",
                 instruction=f"Você é o especialista {area}. Resolva só a sua parte."
                 + (" Se o chamado tiver assunto de outra área, transfira para o colega." if simetrico else ""))


def criar_simples() -> Agent:
    def roteiro(req):
        areas = areas_do(ultima_mensagem(req)) or ["tecnico"]
        return ChamadaTool("transfer_to_agent", {"agent_name": areas[0]})

    return Agent(name="coordenador", model=obter_modelo(roteiro), instruction="Transfira o chamado para a área certa.",
                 sub_agents=[_especialista(a, simetrico=False) for a in AREAS])


def criar_melhorada() -> Agent:
    """O primeiro par a receber é o técnico (balcão de entrada); dali em diante, pares se passam a vez."""
    pares = [_especialista(a, simetrico=True) for a in AREAS]

    def roteiro(req):
        areas = areas_do(ultima_mensagem(req)) or ["tecnico"]
        return ChamadaTool("transfer_to_agent", {"agent_name": areas[0]})

    return Agent(name="entrada", model=obter_modelo(roteiro), instruction="Entregue o chamado ao primeiro par adequado.",
                 sub_agents=pares)


VERSOES = {"simples": versao(criar_simples), "melhorada": versao(criar_melhorada)}
root_agent = criar_melhorada()


def app_financeiro(porta: int = 8001):
    """Serviço A2A do especialista financeiro (Starlette). O Agent Card fica em /.well-known/agent-card.json."""
    from google.adk.a2a.utils.agent_to_a2a import to_a2a

    return to_a2a(_especialista("financeiro", simetrico=False), port=porta)


def financeiro_remoto(url: str = "http://localhost:8001", httpx_client=None) -> Agent:
    """O mesmo especialista consumido via A2A: para o coordenador, é só mais um sub-agente."""
    from google.adk.a2a.agent import RemoteA2aAgent

    return RemoteA2aAgent(name="financeiro", agent_card=f"{url}/.well-known/agent-card.json",
                          description="Resolve assuntos financeiros do chamado.", httpx_client=httpx_client)
