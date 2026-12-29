"""Build the offline reference from the canonical Markdown in this directory."""
from html import escape
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
CHAPTERS = {
    "start.md": ("start", "Start here"),
    "coach.md": ("coach", "Coaching protocol"),
    "practice.md": ("practice", "Practice bench"),
    "structures.md": ("structures", "Structures"),
    "speakers.md": ("speakers", "Speaker studies"),
    "case.md": ("case", "Worked session"),
    "evidence/research.md": ("research", "Research"),
}

STYLE = """
:root { color-scheme: light; --paper: #fcfaf5; --ink: #1b2a30; --accent: #91452c; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 18px/1.62 Georgia, serif; }
nav { position: sticky; top: 0; background: #193438; color: white; padding: 1.6rem; height: 100vh;
      overflow: auto; font: 16px/1.5 system-ui, sans-serif; }
nav a { display: block; padding: .5rem 0; color: #f7f5eb; text-decoration: none; }
nav a:hover, nav a:focus-visible { text-decoration: underline; }
nav strong { display: block; font: 1.6rem Georgia, serif; margin-bottom: 2rem; }
body { display: grid; grid-template-columns: 15rem 1fr; }
main { width: min(100%, 55rem); padding: 1rem 5% 5rem; justify-self: center; min-width: 0; }
article { padding-top: 1rem; }
article + article { border-top: 2px solid #d5d8ce; margin-top: 4rem; }
h1, h2 { font-weight: normal; line-height: 1.12; text-wrap: balance; }
h1 { font-size: clamp(2.4rem, 5vw, 3.65rem); margin: 1rem 0 1.5rem; }
h2 { font-size: 1.75rem; margin: 2.4rem 0 .85rem; color: var(--accent); }
summary { cursor: pointer; color: #006458; font: 1rem/1.6 system-ui, sans-serif; }
details { border-left: 2px solid #d5d8ce; padding-left: 1rem; }
a { color: #006458; text-underline-offset: .15em; }
li { padding: .22em 0; }
ul, ol { padding-left: 1.4em; }
blockquote { border-left: 3px solid #b58152; padding: .1em 1.2em; margin: 1.6rem 0; background: #f4ede0; }
table { border-collapse: collapse; width: 100%; font: .9rem/1.5 system-ui, sans-serif; }
td, th { text-align: left; vertical-align: top; border-bottom: 1px solid #d5d8ce; padding: .75rem; }
th { background: #e4ede8; }
@media (max-width: 780px) {
  body { display: block; font-size: 17px; max-width: 100%; }
  main { overflow-wrap: anywhere; }
  table { table-layout: fixed; }
  h1 { font-size: 2.15rem; }
  nav { position: static; height: auto; padding: .9rem 5%; }
  nav strong { margin-bottom: .35rem; }
  nav a { display: inline-block; margin-right: .75em; font-size: .9rem; }
  td, th { padding: .45rem .25rem; overflow-wrap: anywhere; }
}
@media print {
  body { display: block; font-size: 11pt; }
  nav { display: none; }
  main { width: 100%; padding: 0; }
  article + article { break-before: page; margin-top: 0; }
  h1, h2 { break-after: avoid; }
  tr, blockquote { break-inside: avoid; }
  details:not([open]) > :not(summary) { display: block; }
  details::details-content { content-visibility: visible; }
  summary { display: none; }
}
"""


def speaker_notes(content):
    """Keep the interpretation hidden until the reader has made a prediction."""
    sections = content.split("<h2>")
    for index, section in enumerate(sections):
        lead, marker, notes = section.partition("<p><strong>Observe.</strong>")
        if marker:
            sections[index] = (
                lead + "<details><summary>Open the reading and exercise</summary>"
                + marker + notes + "</details>"
            )
    return "<h2>".join(sections)


def render():
    parser = MarkdownIt("commonmark").enable("table")
    navigation = []
    chapters = []
    for path, (anchor, title) in CHAPTERS.items():
        navigation.append(f'<a href="#{anchor}">{escape(title)}</a>')
        tokens = parser.parse((ROOT / path).read_text(encoding="utf-8"))
        for token in tokens:
            for child in token.children or []:
                if child.type != "link_open":
                    continue
                target = child.attrGet("href")
                if target in CHAPTERS:
                    child.attrSet("href", "#" + CHAPTERS[target][0])
                elif not target.startswith("https://"):
                    raise ValueError(f"Unresolved link in {path}: {target}")
        content = parser.renderer.render(tokens, parser.options, {})
        if path == "speakers.md":
            content = speaker_notes(content)
        chapters.append(f'<article id="{anchor}">{content}</article>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Speaking with a purpose</title><style>{STYLE}</style></head>
<body><nav aria-label="Chapters"><strong>Presentation</strong>{"".join(navigation)}</nav>
<main>{"".join(chapters)}</main></body></html>
"""


if __name__ == "__main__":
    (ROOT / "playbook.html").write_text(render(), encoding="utf-8")
