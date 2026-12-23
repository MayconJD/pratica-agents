"""Valida estrutura, limites de tamanho e links internos. Sai com código 1 se houver erro.

Uso: python scripts/validar.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
SECOES_CONCEITO = [
    "O que é", "Analogia", "Diagrama", "Quando usar", "Quando NÃO usar", "Como medir", "Erro comum", "Links oficiais",
]
ARQUIVOS_PROJETO = ["projeto.yaml", "README.md", "agent.py", "evals.json"]
CHAVES_YAML = ["numero", "nome", "ensina", "nivel", "conceitos", "decisoes"]
IGNORAR = {".venv", ".git", "node_modules", "build", ".pytest_cache"}


def palavras(texto: str) -> int:
    """Conta palavras fora de blocos de código (diagramas não contam)."""
    sem_codigo = re.sub(r"```.*?```", "", texto, flags=re.S)
    return len(re.findall(r"\w+", sem_codigo))


def markdowns() -> list[Path]:
    return [p for p in RAIZ.rglob("*.md") if not IGNORAR & set(p.relative_to(RAIZ).parts)]


def checar_links(erros: list[str]) -> None:
    for md in markdowns():
        texto = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
        texto = re.sub(r"`[^`\n]*`", "", texto)  # código inline não é link
        for alvo in re.findall(r"\]\(([^)\s]+)\)", texto):
            if re.match(r"(https?:|mailto:|#)", alvo):
                continue
            caminho = (md.parent / alvo.split("#")[0]).resolve()
            if not caminho.exists():
                erros.append(f"{md.relative_to(RAIZ).as_posix()}: link quebrado -> {alvo}")


def checar_limites(erros: list[str]) -> None:
    limites = {"CLAUDE.md": 60, ".claude/skills/study-guide/SKILL.md": 150}
    for rel, maximo in limites.items():
        arq = RAIZ / rel
        if not arq.exists():
            erros.append(f"{rel}: não existe")
        elif (n := len(arq.read_text(encoding="utf-8").splitlines())) > maximo:
            erros.append(f"{rel}: {n} linhas (máx. {maximo})")


def checar_conceitos(erros: list[str]) -> None:
    for md in sorted((RAIZ / "conceitos").glob("*.md")):
        texto = md.read_text(encoding="utf-8")
        n = palavras(texto)
        if not 300 <= n <= 500:
            erros.append(f"conceitos/{md.name}: {n} palavras (300 a 500)")
        for secao in SECOES_CONCEITO:
            if not re.search(rf"^## {re.escape(secao)}\s*$", texto, flags=re.M):
                erros.append(f"conceitos/{md.name}: falta a seção '## {secao}'")
        if "```mermaid" not in texto:
            erros.append(f"conceitos/{md.name}: falta diagrama Mermaid")


def checar_decisoes(erros: list[str]) -> None:
    for md in sorted((RAIZ / "decisoes").glob("*.md")):
        texto = md.read_text(encoding="utf-8")
        if "```mermaid" not in texto:
            erros.append(f"decisoes/{md.name}: falta árvore Mermaid")
        if not re.search(r"^\|.*\|\s*$", texto, flags=re.M):
            erros.append(f"decisoes/{md.name}: falta tabela de cenários")
        if "ponto de partida" not in texto.lower():
            erros.append(f"decisoes/{md.name}: limiares precisam ser marcados como 'ponto de partida'")


def checar_projetos(erros: list[str]) -> None:
    numeros = set()
    for pasta in sorted((RAIZ / "projetos").iterdir()):
        if not pasta.is_dir() or pasta.name.startswith((".", "__")):
            continue
        rel = f"projetos/{pasta.name}"
        for arq in ARQUIVOS_PROJETO:
            if not (pasta / arq).exists():
                erros.append(f"{rel}: falta {arq}")
        if not list(pasta.glob("test_*.py")):
            erros.append(f"{rel}: falta test_*.py")
        if (pasta / "README.md").exists() and (n := palavras((pasta / "README.md").read_text(encoding="utf-8"))) > 400:
            erros.append(f"{rel}/README.md: {n} palavras (máx. 400)")
        if (pasta / "evals.json").exists():
            try:
                casos = json.loads((pasta / "evals.json").read_text(encoding="utf-8"))["casos"]
                if not casos or not all({"id", "entrada"} <= set(c) for c in casos):
                    erros.append(f"{rel}/evals.json: cada caso precisa de id e entrada")
            except (json.JSONDecodeError, KeyError) as exc:
                erros.append(f"{rel}/evals.json: inválido ({exc})")
        if (pasta / "projeto.yaml").exists():
            meta = yaml.safe_load((pasta / "projeto.yaml").read_text(encoding="utf-8")) or {}
            for chave in CHAVES_YAML:
                if chave not in meta:
                    erros.append(f"{rel}/projeto.yaml: falta '{chave}'")
            if pasta.name != "_modelo":
                if str(meta.get("numero")) in numeros:
                    erros.append(f"{rel}: número repetido {meta.get('numero')}")
                numeros.add(str(meta.get("numero")))
            for c in meta.get("conceitos") or []:
                if not (RAIZ / "conceitos" / f"{c}.md").exists():
                    erros.append(f"{rel}/projeto.yaml: conceito inexistente '{c}'")
            for d in meta.get("decisoes") or []:
                if not (RAIZ / "decisoes" / f"{d}.md").exists():
                    erros.append(f"{rel}/projeto.yaml: decisão inexistente '{d}'")


def checar_fontes(erros: list[str]) -> None:
    arq = RAIZ / "fontes.yaml"
    if not arq.exists():
        erros.append("fontes.yaml: não existe")
        return
    for tema in (yaml.safe_load(arq.read_text(encoding="utf-8")) or {}).get("temas", []):
        for c in tema.get("conceitos") or []:
            if not (RAIZ / "conceitos" / f"{c}.md").exists():
                erros.append(f"fontes.yaml: conceito inexistente '{c}' em {tema['nome']}")
        for f in tema.get("fontes", []):
            faltam = {"tipo", "titulo", "autor", "url", "idioma"} - set(f)
            if faltam or not str(f.get("url", "")).startswith("https://"):
                erros.append(f"fontes.yaml: fonte incompleta em {tema['nome']}: {sorted(faltam) or f.get('url')}")


def validar() -> list[str]:
    erros: list[str] = []
    for checagem in (checar_limites, checar_conceitos, checar_decisoes, checar_projetos, checar_fontes, checar_links):
        checagem(erros)
    return erros


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    encontrados = validar()
    for e in encontrados:
        print("ERRO", e)
    print(f"{len(encontrados)} erro(s)." if encontrados else "validar.py: tudo certo.")
    sys.exit(1 if encontrados else 0)
