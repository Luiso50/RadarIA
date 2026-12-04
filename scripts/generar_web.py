#!/usr/bin/env python3
"""Genera las páginas HTML de Radar IA a partir de las ediciones en Markdown.

Uso (desde la raíz del repo):
    python scripts/generar_web.py

Lee `ediciones/*.md`, ignora `index.md` y `*-beehiiv.md`, y escribe:
    ediciones/<nombre>.html   una página por edición
    ediciones/index.html      archivo de ediciones

No usa dependencias externas. Si no hay ediciones, genera un archivo vacío.
"""

from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDICIONES = ROOT / "ediciones"

CSS = """
:root { --ink:#121212; --paper:#f7f5ef; --lime:#c6f255; --muted:#696862; --line:#d9d7ce; }
* { box-sizing:border-box; }
body { margin:0; color:var(--ink); background:var(--paper); font-family:"DM Sans",sans-serif; }
.wrap { max-width:820px; margin:0 auto; padding:32px 24px 96px; }
.nav { display:flex; align-items:center; justify-content:space-between; padding-block:20px; border-bottom:1px solid var(--line); }
.brand { font-family:"Space Grotesk",sans-serif; font-size:1.2rem; font-weight:700; letter-spacing:-.08em; text-decoration:none; color:inherit; }
.brand span { background:var(--lime); padding:2px 5px; letter-spacing:-.04em; transform:rotate(-3deg); display:inline-block; }
.nav a:not(.brand) { color:var(--ink); font-size:.9rem; font-weight:700; }
.eyebrow { color:#55632d; font-size:.72rem; font-weight:700; letter-spacing:.11em; }
h1,h2,h3 { font-family:"Space Grotesk",sans-serif; letter-spacing:-.045em; }
h1 { font-size:clamp(2.4rem,6vw,4.2rem); line-height:1.02; margin:38px 0 12px; }
h2 { font-size:1.7rem; margin:44px 0 14px; }
h3 { font-size:1.2rem; margin:30px 0 8px; }
p,li { line-height:1.65; }
.meta { color:var(--muted); font-size:.85rem; margin:0 0 28px; }
.lead { font-size:1.15rem; color:#4b4a45; }
a { color:inherit; text-underline-offset:3px; }
ul,ol { padding-left:22px; }
blockquote { border-left:4px solid var(--lime); margin:28px 0; padding:4px 0 4px 18px; color:var(--muted); }
.item { display:block; padding:24px 0; border-bottom:1px solid var(--line); text-decoration:none; }
.item h2 { margin:6px 0; font-size:1.45rem; }
.item .date { color:var(--muted); font-size:.8rem; letter-spacing:.06em; }
footer { border-top:1px solid var(--line); margin-top:60px; padding-top:20px; color:var(--muted); font-size:.8rem; }
"""


def page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="Radar IA: ediciones de la newsletter semanal sobre herramientas de inteligencia artificial." />
    <title>{html.escape(title)} | Radar IA</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
    <style>{CSS}</style>
  </head>
  <body>
    <div class="wrap">
      <nav class="nav">
        <a class="brand" href="../">RADAR <span>IA</span></a>
        <a href="./">Archivo de ediciones</a>
      </nav>
      <main>
{body}
      </main>
      <footer>RADAR IA · Una newsletter semanal para gente que hace cosas.</footer>
    </div>
  </body>
</html>
"""


def inline(text: str) -> str:
    """Markdown inline -> HTML sobre texto ya escapado."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2" target="_blank" rel="noreferrer">\1</a>',
        text,
    )
    return text


def markdown_to_html(lines: list[str]) -> str:
    out: list[str] = []
    list_type: str | None = None

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            close_list()
            continue

        heading = re.match(r"^(#{2,3})\s+(.+)$", line)
        if heading:
            close_list()
            tag = "h2" if len(heading.group(1)) == 2 else "h3"
            out.append(f"<{tag}>{inline(html.escape(heading.group(2)))}</{tag}>")
            continue

        bullet = re.match(r"^[-*]\s+(.+)$", line)
        numbered = re.match(r"^\d+\.\s+(.+)$", line)
        if bullet or numbered:
            wanted = "ul" if bullet else "ol"
            if list_type != wanted:
                close_list()
                out.append(f"<{wanted}>")
                list_type = wanted
            content = (bullet or numbered).group(1)
            out.append(f"<li>{inline(html.escape(content))}</li>")
            continue

        close_list()
        out.append(f"<p>{inline(html.escape(line))}</p>")

    close_list()
    return "\n".join(out)


def parse_edition(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = path.stem.replace("-", " ").capitalize()
    fecha = ""
    lectura = ""
    content_start = 0

    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("# ") and i == 0:
            title = stripped[2:].strip()
            content_start = i + 1
        elif stripped.startswith("> Fecha:"):
            fecha = stripped.split(":", 1)[1].strip()
        elif stripped.startswith("> Lectura:"):
            lectura = stripped.split(":", 1)[1].strip()

    body_lines = [
        line for line in lines[content_start:]
        if not line.strip().startswith("> Fecha:")
        and not line.strip().startswith("> Lectura:")
    ]
    return {
        "title": title,
        "fecha": fecha or path.stem[:10],
        "lectura": lectura,
        "stem": path.stem,
        "html": markdown_to_html(body_lines),
    }


def main() -> None:
    EDICIONES.mkdir(parents=True, exist_ok=True)
    files = sorted(
        (
            p for p in EDICIONES.glob("*.md")
            if not p.name.startswith("index")
            and not p.name.endswith("-beehiiv.md")
        ),
        reverse=True,
    )

    editions = [parse_edition(p) for p in files]
    for ed in editions:
        meta = f'<p class="meta">{html.escape(ed["fecha"])}'
        if ed["lectura"]:
            meta += f" · {html.escape(ed['lectura'])} de lectura"
        meta += "</p>"
        body = f'<p class="eyebrow">EDICIÓN RADAR IA</p>\n<h1>{html.escape(ed["title"])}</h1>\n{meta}\n{ed["html"]}'
        (EDICIONES / f'{ed["stem"]}.html').write_text(
            page(ed["title"], body), encoding="utf-8"
        )

    if editions:
        items = []
        for ed in editions:
            items.append(
                f'<a class="item" href="./{html.escape(ed["stem"])}.html">'
                f'<span class="date">{html.escape(ed["fecha"])}</span>'
                f"<h2>{html.escape(ed['title'])}</h2></a>"
            )
        archive_body = (
            '<p class="eyebrow">ARCHIVO</p>\n<h1>Ediciones de Radar IA</h1>\n'
            '<p class="lead">Tres herramientas, un caso práctico y las mejores ofertas. Cada martes.</p>\n'
            + "\n".join(items)
        )
    else:
        archive_body = (
            '<p class="eyebrow">ARCHIVO</p>\n<h1>Ediciones de Radar IA</h1>\n'
            '<p class="lead">Todavía no hay ediciones publicadas. La primera llegará el martes.</p>'
        )

    (EDICIONES / "index.html").write_text(
        page("Archivo de ediciones", archive_body), encoding="utf-8"
    )
    print(f"[Radar IA] {len(editions)} edición(es) procesadas.")
    for ed in editions:
        print(f"  - {ed['stem']}.html")
    print(f"  - index.html")


if __name__ == "__main__":
    main()
