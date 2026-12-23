"""Gera INDICE.md e llms.txt a partir de projeto.yaml, conceitos/ e decisoes/. Nunca edite à mão.

Também atualiza o trecho do README.md entre <!-- indice:inicio --> e <!-- indice:fim -->.
Uso: python scripts/gerar_indice.py
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
NIVEIS = {"iniciante": "iniciante", "intermediario": "intermediário", "avancado": "avançado"}


def titulo(md: Path) -> str:
    for linha in md.read_text(encoding="utf-8").splitlines():
        if linha.startswith("# "):
            return linha[2:].strip()
    return md.stem


def resumo(md: Path) -> str:
    """Primeira frase da seção '## O que é' (ou primeiro parágrafo)."""
    texto = md.read_text(encoding="utf-8")
    m = re.search(r"## O que é\s*\n+(.+?)(?:\n\n|$)", texto, flags=re.S) or re.search(r"^(?!#)(\w.+)$", texto, flags=re.M)
    frase = m.group(1).strip().replace("\n", " ") if m else ""
    return re.split(r"(?<=\.)\s", frase)[0]


def projetos() -> list[tuple[Path, dict]]:
    itens = []
    for p in sorted((RAIZ / "projetos").glob("[0-9]*/projeto.yaml")):
        itens.append((p.parent, yaml.safe_load(p.read_text(encoding="utf-8"))))
    return itens


def tabela_projetos(prefixo: str = "") -> str:
    linhas = ["| # | Projeto | Ensina | Nível |", "|---|---|---|---|"]
    for pasta, m in projetos():
        linhas.append(f"| {m['numero']} | [{m['nome']}]({prefixo}projetos/{pasta.name}/README.md) | {m['ensina']} | {NIVEIS.get(m['nivel'], m['nivel'])} |")
    return "\n".join(linhas)


def lista(pasta: str, prefixo: str = "") -> str:
    return "\n".join(
        f"- [{titulo(md)}]({prefixo}{pasta}/{md.name}): {resumo(md)}" for md in sorted((RAIZ / pasta).glob("*.md"))
    )


def onde_aparece() -> dict[str, list[str]]:
    """conceito/decisão -> projetos que o usam."""
    mapa: dict[str, list[str]] = {}
    for _, m in projetos():
        for item in (m.get("conceitos") or []) + (m.get("decisoes") or []):
            mapa.setdefault(item, []).append(str(m["numero"]))
    return mapa


def gerar() -> None:
    mapa = onde_aparece()
    usos = "\n".join(f"| {k} | {', '.join(v)} |" for k, v in sorted(mapa.items()))
    indice = f"""# Índice

> Gerado por `scripts/gerar_indice.py`. Não edite à mão.

## Projetos
{tabela_projetos()}

## Conceitos
{lista("conceitos")}

## Guias de decisão
{lista("decisoes")}

## Onde cada conceito aparece
| conceito ou decisão | projetos |
|---|---|
{usos}
"""
    (RAIZ / "INDICE.md").write_text(indice, encoding="utf-8")

    llms = f"""# estudos-llm

> Repositório em pt-BR que ensina a arquitetar agentes de IA com Google ADK 2.x, em 20 projetos.
> Abra só a página necessária. Índice gerado por scripts/gerar_indice.py.

## Conceitos
{lista("conceitos")}

## Decisões
{lista("decisoes")}

## Projetos
""" + "\n".join(f"- [{m['nome']}](projetos/{p.name}/README.md): {m['ensina']}" for p, m in projetos()) + "\n"
    (RAIZ / "llms.txt").write_text(llms, encoding="utf-8")

    readme = RAIZ / "README.md"
    if readme.exists():
        texto = readme.read_text(encoding="utf-8")
        novo = re.sub(
            r"(<!-- indice:inicio -->).*?(<!-- indice:fim -->)",
            lambda m: f"{m.group(1)}\n{tabela_projetos()}\n{m.group(2)}",
            texto,
            flags=re.S,
        )
        readme.write_text(novo, encoding="utf-8")


if __name__ == "__main__":
    gerar()
    print("INDICE.md, llms.txt e README.md atualizados.")
