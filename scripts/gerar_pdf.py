"""Gera guia-completo.pdf a partir dos .md do repositório. Não escreve texto novo: só monta.

Ordem: capa, sumário, conceitos, guias de decisão, projetos. Diagramas Mermaid viram PNG.

Requisitos (fora do Python):
- mermaid-cli: `npm i -g @mermaid-js/mermaid-cli` (ou defina MMDC com o caminho do executável)
- Chrome ou Chromium: detectado nos caminhos comuns (ou defina CHROME)
  Dica: com PUPPETEER_SKIP_DOWNLOAD=true o mermaid-cli não baixa outro Chromium; este script
  aponta o mmdc para o mesmo Chrome.

Uso: pip install -e ".[pdf]" && python scripts/gerar_pdf.py
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import markdown

RAIZ = Path(__file__).resolve().parent.parent
BUILD = RAIZ / "build" / "pdf"
SAIDA = RAIZ / "guia-completo.pdf"
CHROMES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
]
GRUPOS_CONCEITOS = [
    ("Fundamentos", ["mcp", "loop-do-agente", "multiagentes", "agent-harness", "ai-gateway", "guardrails",
                     "custo-inferencia", "evals", "observabilidade"]),
    ("Conhecimento", ["rag-basico", "rag-hibrido", "rag-reranking", "rag-agentico", "graphrag", "cag", "kag",
                      "jev", "memoria", "text-to-sql"]),
    ("Outros", ["engenharia-de-contexto", "humano-no-loop", "a2a"]),
]
ORDEM_DECISOES = ["um-ou-varios-agentes", "camada-de-conhecimento", "qual-rag", "workflow-ou-autonomo", "tool-mcp-ou-agente"]
CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: "Segoe UI", "Noto Sans", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1d1d1f; }
h1 { font-size: 20pt; border-bottom: 2px solid #2c5282; padding-bottom: 4px; break-before: page; color: #1a365d; }
h2 { font-size: 13.5pt; color: #2c5282; margin-top: 18px; break-after: avoid; }
h3 { font-size: 11.5pt; break-after: avoid; }
.parte { break-before: page; text-align: center; padding-top: 90mm; font-size: 26pt; color: #1a365d; }
.capa { text-align: center; padding-top: 70mm; }
.capa h1 { border: 0; font-size: 30pt; break-before: avoid; }
.capa p { font-size: 13pt; color: #4a5568; }
.sumario { break-before: page; }
.sumario ol { font-size: 9pt; line-height: 1.25; margin: 2px 0; }
.sumario > ol > li { margin-top: 6px; }
.sumario a { color: #1d1d1f; text-decoration: none; }
pre { background: #f4f6f8; padding: 8px 10px; border-radius: 4px; font-size: 8.5pt; white-space: pre-wrap; break-inside: avoid; }
code { font-family: Consolas, "DejaVu Sans Mono", monospace; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9pt; break-inside: avoid; }
th, td { border: 1px solid #cbd5e0; padding: 4px 6px; vertical-align: top; }
th { background: #edf2f7; }
blockquote { border-left: 3px solid #90cdf4; margin: 8px 0; padding: 2px 10px; color: #4a5568; }
img.mermaid { display: block; max-width: 100%; max-height: 200mm; margin: 10px auto; break-inside: avoid; }
a { color: #2b6cb0; }
"""


def ancora(caminho: Path) -> str:
    return "doc-" + re.sub(r"[^a-z0-9]+", "-", caminho.relative_to(RAIZ).as_posix().lower()).strip("-")


def achar_chrome() -> str:
    for c in [os.getenv("CHROME"), *CHROMES, shutil.which("chrome"), shutil.which("google-chrome")]:
        if c and Path(c).exists():
            return c
    sys.exit("Chrome não encontrado. Defina CHROME com o caminho do executável.")


def achar_mmdc() -> list[str]:
    if os.getenv("MMDC"):
        return [os.environ["MMDC"]]
    if exe := shutil.which("mmdc"):
        return [exe]
    return [shutil.which("npx") or "npx", "-y", "@mermaid-js/mermaid-cli"]


def renderizar_mermaid(codigo: str, chrome: str) -> Path:
    """PNG em build/pdf/mermaid/<hash>.png, com cache: só renderiza o que mudou."""
    pasta = BUILD / "mermaid"
    pasta.mkdir(parents=True, exist_ok=True)
    nome = hashlib.sha1(codigo.encode()).hexdigest()[:12]
    png = pasta / f"{nome}.png"
    if png.exists():
        return png
    fonte = pasta / f"{nome}.mmd"
    fonte.write_text(codigo, encoding="utf-8")
    config = pasta / "puppeteer.json"
    config.write_text(json.dumps({"executablePath": chrome, "args": ["--no-sandbox"]}), encoding="utf-8")
    cmd = achar_mmdc() + ["-i", str(fonte), "-o", str(png), "-s", "2", "-b", "white", "-p", str(config)]
    proc = subprocess.run(cmd, capture_output=True, text=True, shell=os.name == "nt" and cmd[0].endswith(".cmd"))
    if proc.returncode != 0 or not png.exists():
        raise RuntimeError(f"mermaid falhou em {fonte}:\n{proc.stderr[-800:]}")
    return png


def separar_listas(texto: str) -> str:
    """GitHub aceita lista colada no parágrafo anterior; o python-markdown exige linha em branco."""
    saida, em_bloco, anterior = [], False, ""
    for linha in texto.splitlines():
        if linha.startswith("```"):
            em_bloco = not em_bloco
        eh_item = re.match(r"\s*([-*]|\d+\.)\s", linha) is not None
        if not em_bloco and eh_item and anterior.strip() and not re.match(r"\s*([-*]|\d+\.)\s|\s", anterior):
            saida.append("")
        saida.append(linha)
        anterior = linha
    return "\n".join(saida)


def converter(md: Path, mapa: dict[Path, str], chrome: str) -> str:
    texto = separar_listas(md.read_text(encoding="utf-8"))

    def diagrama(m: re.Match) -> str:
        png = renderizar_mermaid(m.group(1).strip(), chrome)
        return f'\n<img class="mermaid" src="{png.relative_to(BUILD).as_posix()}" alt="diagrama">\n'

    texto = re.sub(r"```mermaid\n(.*?)```", diagrama, texto, flags=re.S)
    corpo = markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists"])

    def link(m: re.Match) -> str:
        alvo = m.group(1)
        if re.match(r"(https?:|mailto:|#)", alvo):
            return m.group(0)
        destino = (md.parent / alvo.split("#")[0]).resolve()
        if destino.is_dir() and (destino / "README.md").exists():
            destino = destino / "README.md"
        return f'href="#{mapa[destino]}"' if destino in mapa else 'href="#"'

    corpo = re.sub(r'href="([^"]+)"', link, corpo)
    return f'<section id="{mapa[md.resolve()]}">{corpo}</section>'


def documentos() -> list[tuple[str, list[Path]]]:
    conceitos = [RAIZ / "conceitos" / f"{n}.md" for _, nomes in GRUPOS_CONCEITOS for n in nomes]
    extras = sorted(set((RAIZ / "conceitos").glob("*.md")) - set(conceitos))  # conceitos novos de PRs
    ordem = [RAIZ / "decisoes" / f"{n}.md" for n in ORDEM_DECISOES]
    decisoes = ordem + sorted(set((RAIZ / "decisoes").glob("*.md")) - set(ordem))
    projetos = sorted((RAIZ / "projetos").glob("[0-9]*/README.md"))
    return [("Conceitos", conceitos + extras), ("Guias de decisão", decisoes), ("Projetos", projetos), ("Fontes", [RAIZ / "FONTES.md"])]


def titulo(md: Path) -> str:
    linha = next((li for li in md.read_text(encoding="utf-8").splitlines() if li.startswith("# ")), md.stem)
    return linha.lstrip("# ").strip()


def montar(chrome: str) -> Path:
    partes = documentos()
    mapa = {md.resolve(): ancora(md) for _, docs in partes for md in docs}
    n_proj = len(list((RAIZ / "projetos").glob("[0-9]*/projeto.yaml")))
    capa_titulo = titulo(RAIZ / "README.md")
    html_partes = [f'<div class="capa"><h1>{html.escape(capa_titulo)}</h1>'
                   f"<p>{len(partes[0][1])} conceitos · {len(partes[1][1])} guias de decisão · {n_proj} projetos</p>"
                   f"<p>{date.today():%d/%m/%Y}</p></div>"]
    itens = "".join(
        f"<li><b>{nome}</b><ol>" + "".join(f'<li><a href="#{mapa[d.resolve()]}">{html.escape(titulo(d))}</a></li>' for d in docs) + "</ol></li>"
        for nome, docs in partes
    )
    html_partes.append(f'<div class="sumario"><h2>Sumário</h2><ol>{itens}</ol></div>')
    for nome, docs in partes:
        html_partes.append(f'<div class="parte">{nome}</div>')
        html_partes += [converter(md, mapa, chrome) for md in docs]
    pagina = f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(html_partes)}</body></html>'
    BUILD.mkdir(parents=True, exist_ok=True)
    arquivo = BUILD / "guia.html"
    arquivo.write_text(pagina, encoding="utf-8")
    return arquivo


def imprimir(arquivo: Path, chrome: str) -> None:
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
           f"--print-to-pdf={SAIDA}", arquivo.as_uri()]
    subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    if not SAIDA.exists():
        sys.exit("Chrome não gerou o PDF.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    chrome = achar_chrome()
    pagina = montar(chrome)
    imprimir(pagina, chrome)
    print(f"{SAIDA.name}: {SAIDA.stat().st_size // 1024} KB")
