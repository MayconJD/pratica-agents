"""Linha de comando para conversar com um projeto e ler traces.

python -m comum.cli perguntar projetos/01-assistente-faq "Qual o prazo de troca?" [--versao melhorada]
python -m comum.cli traces [--ultimos 10]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from comum import tracing
from comum.projeto import carregar_agent


def perguntar(pasta: Path, texto: str, versao: str | None) -> None:
    modulo = carregar_agent(pasta)
    nome = versao or next(iter(modulo.VERSOES))
    res = asyncio.run(modulo.VERSOES[nome]()(texto))
    print(res.texto)
    print(
        json.dumps(
            {
                "versao": nome,
                "latencia_s": round(res.latencia_s, 3),
                "tokens": res.tokens_entrada + res.tokens_saida,
                "chamadas_llm": res.chamadas_llm,
                "tools": res.tools,
                "custo_usd": res.custo_usd if res.custo_usd is not None else "a medir",
                "erro": res.erro,
            },
            ensure_ascii=False,
        ),
        file=sys.stderr,
    )


def traces(ultimos: int) -> None:
    for s in tracing.ler()[-ultimos:]:
        recuo = "  " if s.get("pai") else ""
        print(f"{recuo}{s['nome']:<22} {s['duracao_s']:>7.3f}s {s.get('status')} {s.get('tools', '')}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("perguntar")
    p.add_argument("pasta", type=Path)
    p.add_argument("texto")
    p.add_argument("--versao")
    t = sub.add_parser("traces")
    t.add_argument("--ultimos", type=int, default=20)
    args = parser.parse_args()
    if args.cmd == "perguntar":
        perguntar(args.pasta, args.texto, args.versao)
    else:
        traces(args.ultimos)


if __name__ == "__main__":
    main()
