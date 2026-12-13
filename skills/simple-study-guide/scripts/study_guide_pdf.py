#!/usr/bin/env python3
"""Render monochrome, fluent-prose PDF study guides with League Spartan and offline KaTeX."""

from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = SKILL_DIR / "assets"
FONT_DIR = ASSETS_DIR / "fonts"
KATEX_DIR = ASSETS_DIR / "katex"
KATEX_FONT_DIR = KATEX_DIR / "fonts"


def _b64_file(path: Path, mime: str) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def img_uri(path: Path) -> str:
    """Convert PNG, JPG, JPEG, WEBP, or SVG file into a self-contained data URI."""
    ext = path.suffix.lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
    }
    return _b64_file(path, mime_map.get(ext, "image/png"))


def build_league_spartan_css(font_dir: Path = FONT_DIR) -> str:
    """Generate embedded @font-face declarations for all bundled League Spartan weights."""
    weights = [
        ("LeagueSpartan-ExtraLight.otf", 200),
        ("LeagueSpartan-Light.otf", 300),
        ("LeagueSpartan-Regular.otf", 400),
        ("LeagueSpartan-Medium.otf", 500),
        ("LeagueSpartan-SemiBold.otf", 600),
        ("LeagueSpartan-Bold.otf", 700),
        ("LeagueSpartan-ExtraBold.otf", 800),
        ("LeagueSpartan-Black.otf", 900),
    ]
    rules = []
    for fname, weight in weights:
        fpath = font_dir / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing bundled font: {fpath}")
        uri = _b64_file(fpath, "font/opentype")
        rules.append(
            f"""@font-face {{
  font-family: 'League Spartan';
  src: url('{uri}') format('opentype');
  font-weight: {weight};
  font-style: normal;
}}"""
        )
    return "\n".join(rules)


def build_offline_katex(
    katex_dir: Path = KATEX_DIR,
    katex_font_dir: Path = KATEX_FONT_DIR,
) -> tuple[str, str, str]:
    """Return CSS (with inlined .woff2 fonts), katex.min.js, and auto-render.js."""
    css_raw = (katex_dir / "katex.min.css").read_text(encoding="utf-8")

    def repl_font(match: re.Match[str]) -> str:
        fname = Path(match.group(1)).name
        if fname.endswith(".woff2"):
            fpath = katex_font_dir / fname
            if fpath.exists():
                return f"url('{_b64_file(fpath, 'font/woff2')}')"
        return "url('')"

    css_inlined = re.sub(r"url\(([^)]+)\)", repl_font, css_raw)
    katex_js = (katex_dir / "katex.min.js").read_text(encoding="utf-8")
    auto_render_js = (katex_dir / "auto-render.js").read_text(encoding="utf-8")
    return css_inlined, katex_js, auto_render_js


def code_block(text: str) -> str:
    """Wrap raw source/terminal snippet safely inside <pre><code>."""
    return f"<pre><code>{html.escape(text)}</code></pre>"


def lint_prose_body(body_html: str) -> None:
    """Reject semicolons, em-dashes, en-dashes, and subheadings in prose text."""
    no_code = re.sub(r"<pre>.*?</pre>", " ", body_html, flags=re.S)
    no_math = re.sub(r"\$\$.*?\$\$|\$.*?\$", " ", no_code, flags=re.S)
    text_only = html.unescape(re.sub(r"<[^>]+>", " ", no_math))

    errors: list[str] = []
    for char, label in [(";", "semicolon"), ("—", "em-dash"), ("–", "en-dash")]:
        if char in text_only:
            idx = text_only.index(char)
            snippet = text_only[max(0, idx - 35) : idx + 35]
            errors.append(f"Found forbidden {label} near: {snippet!r}")
    if re.search(r"<h[2-6]\b", body_html):
        errors.append("Found forbidden subheading tag <h2>..<h6>.")
    if errors:
        raise ValueError("Prose style check failed:\n" + "\n".join(errors))


def _render_table(tbl: dict) -> str:
    headers = tbl["headers"]
    widths = tbl.get("widths") or ["" for _ in headers]
    ths = []
    for h, w in zip(headers, widths):
        style = f' style="width: {w};"' if w else ""
        ths.append(f"<th{style}>{h}</th>")
    rows_html = []
    for row in tbl["rows"]:
        tds = "".join(f"<td>{cell}</td>" for cell in row)
        rows_html.append(f"    <tr>{tds}</tr>")
    return (
        "<table>\n  <thead>\n    <tr>"
        + "".join(ths)
        + "</tr>\n  </thead>\n  <tbody>\n"
        + "\n".join(rows_html)
        + "\n  </tbody>\n</table>"
    )


def steps_box(title: str, lines: list[str]) -> dict:
    """Create a structured line-by-line worked example or solution box."""
    return {"type": "steps", "title": title, "lines": lines}


def anatomy_box(title: str, lines: list[str]) -> dict:
    """Create a plain-English piece-by-piece formula breakdown box."""
    return {"type": "anatomy", "title": title, "lines": lines}


def list_box(title: str, items: list[str]) -> dict:
    """Create a spacious separated-line list box for multi-part components."""
    return {"type": "list", "title": title, "items": items}


def _render_structured_box(block: dict, css_class: str) -> str:
    title = block.get("title", "")
    lines = block.get("lines") if "lines" in block else block.get("items", [])
    title_html = f'  <p class="box-title">{title}</p>\n' if title else ""
    lines_html = "\n".join(f'  <p class="box-line">{line}</p>' for line in lines)
    return f'<div class="structured-box {css_class}">\n{title_html}{lines_html}\n</div>'


def render_sections_spec(spec: dict, base_dir: Path) -> str:
    """Compile structured JSON section blocks or raw body_html into document HTML."""
    img_map: dict[str, str] = {}
    for key, raw_path in spec.get("images", {}).items():
        p = Path(raw_path)
        if not p.is_absolute():
            p = base_dir / p
        img_map[key] = img_uri(p)

    if "body_html" in spec:
        body_html = spec["body_html"]
    elif "body_html_file" in spec:
        hf = Path(spec["body_html_file"])
        if not hf.is_absolute():
            hf = base_dir / hf
        body_html = hf.read_text(encoding="utf-8")
    else:
        chunks: list[str] = []
        for idx, sec in enumerate(spec.get("sections", [])):
            stype = sec.get("type", "text")
            if stype == "text":
                cls = "text-page first-section" if (idx == 0 or sec.get("first")) else "text-page"
                inner = [f"<h1>{sec['heading']}</h1>"]
                for block in sec.get("blocks", []):
                    btype = block.get("type", "paragraph")
                    if btype == "paragraph":
                        inner.append(f"<p>\n{block['html']}\n</p>")
                    elif btype == "math":
                        inner.append(f'<div class="math-box">\n$${block["latex"]}$$\n</div>')
                    elif btype == "code":
                        inner.append(code_block(block["code"]))
                    elif btype == "table":
                        inner.append(_render_table(block))
                    elif btype == "steps":
                        inner.append(_render_structured_box(block, "steps-box"))
                    elif btype == "anatomy":
                        inner.append(_render_structured_box(block, "anatomy-box"))
                    elif btype == "list":
                        inner.append(_render_structured_box(block, "list-box"))
                    elif btype == "raw":
                        inner.append(block["html"])
                if sec.get("transition"):
                    inner.append(f'<p class="transition">\n{sec["transition"]}\n</p>')
                chunks.append(f'<section class="{cls}">\n' + "\n\n".join(inner) + "\n</section>")
            elif stype in ("landscape", "portrait_visual"):
                img_key = sec["image"]
                uri = img_map.get(img_key) or img_uri(
                    Path(img_key) if Path(img_key).is_absolute() else base_dir / img_key
                )
                img_cls = "landscape-img" if stype == "landscape" else "portrait-img"
                div_cls = "landscape-page" if stype == "landscape" else "portrait-visual-page"
                alt = html.escape(sec.get("alt", "Study guide diagram"))
                chunks.append(
                    f'<div class="{div_cls}">\n  <div class="visual-wrap">\n'
                    f'    <img src="{uri}" class="{img_cls}" alt="{alt}" />\n'
                    f'    <p class="caption">\n      {sec["caption"]}\n    </p>\n'
                    f"  </div>\n</div>"
                )
            elif stype == "landscape_pair":
                cols = []
                for side in ("left", "right"):
                    item = sec[side]
                    ik = item["image"]
                    uri = img_map.get(ik) or img_uri(
                        Path(ik) if Path(ik).is_absolute() else base_dir / ik
                    )
                    alt = html.escape(item.get("alt", "Visual panel"))
                    cols.append(
                        f'      <div class="pair-col">\n'
                        f'        <img src="{uri}" class="pair-img" alt="{alt}" />\n'
                        f'        <p class="subcaption">{item["caption"]}</p>\n'
                        f"      </div>"
                    )
                chunks.append(
                    '<div class="landscape-page">\n  <div class="visual-wrap">\n    <div class="pair-row">\n'
                    + "\n".join(cols)
                    + f'\n    </div>\n    <p class="caption">\n      {sec["caption"]}\n    </p>\n'
                    "  </div>\n</div>"
                )
        body_html = "\n\n".join(chunks)

    for key, uri in img_map.items():
        body_html = body_html.replace(f"__IMG_{key.upper()}__", uri)
    for key, raw_code in spec.get("code_blocks", {}).items():
        body_html = body_html.replace(f"__CODE_{key.upper()}__", code_block(raw_code))
    return body_html


def find_headless_browser() -> str | None:
    """Locate Chrome, Chromium, or Edge across Linux, WSL, macOS, and Windows."""
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found

    candidates = [
        "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe",
        "/mnt/c/Program Files (x86)/Google/Chrome/Application/chrome.exe",
        "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
        "/mnt/c/Program Files/Microsoft/Edge/Application/msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
    ]
    for cand in candidates:
        if cand and Path(cand).exists():
            return cand
    return None


def build_study_guide_pdf(
    title: str,
    body_html: str,
    out_pdf: Path,
    out_html: Path | None = None,
    skip_lint: bool = False,
) -> Path:
    """Render HTML with embedded fonts + KaTeX and compile cleanly to PDF."""
    if not skip_lint:
        lint_prose_body(body_html)

    font_css = build_league_spartan_css()
    katex_css, katex_js, auto_render_js = build_offline_katex()

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
{font_css}
{katex_css}

@page {{
  size: A4 portrait;
  margin: 12mm 16mm 12mm 16mm;
}}

@page landscape_page {{
  size: A4 landscape;
  margin: 10mm 14mm 10mm 14mm;
}}

@page portrait_visual {{
  size: A4 portrait;
  margin: 12mm 14mm 12mm 14mm;
}}

* {{
  box-sizing: border-box;
}}

html, body {{
  margin: 0;
  padding: 0;
  font-family: 'League Spartan', sans-serif;
  font-size: 12.3pt;
  font-weight: 400;
  line-height: 1.55;
  color: #111827;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}

p, li, td, th, div, span, figcaption {{
  font-family: 'League Spartan', sans-serif;
  line-height: 1.55;
}}

section.text-page {{
  break-before: page;
  page-break-before: always;
}}

section.first-section {{
  break-before: auto;
  page-break-before: auto;
}}

h1 {{
  font-family: 'League Spartan', sans-serif;
  font-size: 18pt;
  font-weight: 700;
  line-height: 1.3;
  color: #000000;
  margin: 0 0 10pt 0;
  padding: 0;
  border: none;
  break-after: avoid;
  page-break-after: avoid;
}}

p {{
  margin: 0 0 7.5pt 0;
  text-align: justify;
  text-justify: inter-word;
}}

p.transition {{
  margin-top: 7.5pt;
  padding: 6.5pt 10pt;
  background: #f9fafb;
  border-left: 2.5pt solid #374151;
  color: #1f2937;
  font-weight: 500;
  text-align: justify;
  text-justify: inter-word;
  break-inside: avoid;
  page-break-inside: avoid;
}}

strong {{
  font-weight: 700;
  color: #000000;
}}

.code-pill {{
  font-weight: 600;
  color: #111827;
  background: #f3f4f6;
  padding: 0.5pt 3.5pt;
  border-radius: 2.5pt;
}}

.math-box {{
  margin: 6pt 0 9pt 0;
  padding: 6.5pt 11pt;
  background: #f9fafb;
  border: 0.75pt solid #d1d5db;
  border-radius: 3pt;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.structured-box {{
  margin: 5pt 0 8pt 0;
  padding: 6.5pt 10pt;
  border-radius: 3pt;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.steps-box {{
  background: #f9fafb;
  border: 0.75pt solid #d1d5db;
  border-left: 2.5pt solid #374151;
}}

.anatomy-box {{
  background: #f4f7fb;
  border: 0.75pt solid #cbd5e1;
  border-left: 2.5pt solid #334155;
}}

.list-box {{
  background: #fbfcfd;
  border: 0.75pt solid #d1d5db;
  border-left: 2.5pt solid #4b5563;
}}

.box-title {{
  margin: 0 0 3.5pt 0;
  text-align: left;
  font-size: 11.5pt;
  font-weight: 700;
  color: #000000;
}}

.box-line {{
  margin: 0 0 2.8pt 0;
  text-align: left;
  font-size: 11.4pt;
  line-height: 1.48;
}}

.list-box .box-line {{
  margin-bottom: 4.5pt;
}}

.structured-box .box-line:last-child {{
  margin-bottom: 0;
}}

.katex {{
  font-size: 1.03em;
  color: #000000;
  white-space: nowrap;
}}

pre {{
  margin: 6pt 0 9pt 0;
  padding: 7.5pt 11pt;
  background: #f9fafb;
  border: 0.75pt solid #d1d5db;
  border-left: 2.5pt solid #4b5563;
  border-radius: 3pt;
  font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace;
  font-size: 10.6pt;
  line-height: 1.55;
  color: #111827;
  white-space: pre-wrap;
  word-break: break-word;
  break-inside: avoid;
  page-break-inside: avoid;
}}

pre code {{
  font-family: inherit;
  font-size: inherit;
  line-height: 1.55;
}}

table {{
  width: 100%;
  border-collapse: collapse;
  margin: 6pt 0 9pt 0;
  font-size: 11pt;
}}

thead {{
  display: table-header-group;
}}

tr {{
  break-inside: avoid;
  page-break-inside: avoid;
}}

th {{
  background: #e5e7eb;
  color: #000000;
  font-weight: 700;
  text-align: left;
  padding: 3.8pt 6pt;
  border: 0.6pt solid #9ca3af;
}}

td {{
  padding: 3.1pt 6pt;
  border: 0.6pt solid #d1d5db;
  vertical-align: top;
}}

tbody tr:nth-child(even) td {{
  background: #f9fafb;
}}

.landscape-page {{
  page: landscape_page;
  break-before: page;
  page-break-before: always;
  break-after: page;
  page-break-after: always;
  width: 100%;
  height: 184mm;
  display: flex;
  align-items: center;
  justify-content: center;
}}

.portrait-visual-page {{
  page: portrait_visual;
  break-before: page;
  page-break-before: always;
  break-after: page;
  page-break-after: always;
  width: 100%;
  height: 266mm;
  display: flex;
  align-items: center;
  justify-content: center;
}}

.visual-wrap {{
  width: 100%;
  text-align: center;
}}

.landscape-img {{
  display: block;
  margin: 0 auto;
  max-width: 100%;
  max-height: 142mm;
  width: auto;
  height: auto;
  border: none;
}}

.portrait-img {{
  display: block;
  margin: 0 auto;
  max-width: 100%;
  max-height: 210mm;
  width: auto;
  height: auto;
  border: none;
}}

.pair-row {{
  display: flex;
  gap: 12pt;
  align-items: flex-start;
  justify-content: center;
  width: 100%;
}}

.pair-col {{
  flex: 1;
  text-align: center;
}}

.pair-img {{
  display: block;
  margin: 0 auto;
  width: 100%;
  max-height: 118mm;
  object-fit: contain;
  border: none;
}}

.caption {{
  margin: 8pt auto 0 auto;
  max-width: 96%;
  font-size: 11.6pt;
  line-height: 1.55;
  color: #1f2937;
  text-align: justify;
  text-justify: inter-word;
}}

.subcaption {{
  margin: 6pt 0 0 0;
  font-size: 11.2pt;
  line-height: 1.55;
  color: #1f2937;
  text-align: justify;
  text-justify: inter-word;
}}
</style>
</head>
<body>
{body_html}

<script>
{katex_js}
</script>
<script>
{auto_render_js}
</script>
<script>
document.addEventListener("DOMContentLoaded", function() {{
  renderMathInElement(document.body, {{
    delimiters: [
      {{left: "$$", right: "$$", display: true}},
      {{left: "$", right: "$", display: false}}
    ],
    throwOnError: true
  }});
}});
</script>
</body>
</html>
"""

    out_pdf = out_pdf.resolve()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    html_target = (out_html or out_pdf.with_suffix(".html")).resolve()
    html_target.parent.mkdir(parents=True, exist_ok=True)
    html_target.write_text(html_doc, encoding="utf-8")

    browser = find_headless_browser()
    if not browser:
        raise RuntimeError(
            f"No headless Chrome/Chromium/Edge binary found; standalone HTML saved at {html_target}"
        )

    if browser.lower().endswith(".exe") and shutil.which("wslpath"):
        html_arg = subprocess.check_output(["wslpath", "-w", str(html_target)], text=True).strip()
        pdf_arg = subprocess.check_output(["wslpath", "-w", str(out_pdf)], text=True).strip()
    else:
        html_arg = html_target.as_uri()
        pdf_arg = str(out_pdf)

    subprocess.run(
        [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            "--virtual-time-budget=4000",
            f"--print-to-pdf={pdf_arg}",
            html_arg,
        ],
        check=True,
    )
    print(f"Wrote PDF: {out_pdf} ({out_pdf.stat().st_size} bytes)")
    return out_pdf


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile a study guide spec JSON into a PDF.")
    parser.add_argument("--spec", required=True, type=Path, help="Path to JSON guide specification")
    parser.add_argument("--out-pdf", required=True, type=Path, help="Destination PDF path")
    parser.add_argument("--out-html", type=Path, default=None, help="Optional HTML output path")
    parser.add_argument("--skip-lint", action="store_true", help="Disable strict prose linter")
    args = parser.parse_args()

    spec_path = args.spec.resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    body_html = render_sections_spec(spec, spec_path.parent)
    build_study_guide_pdf(
        title=spec.get("title", "Study Guide"),
        body_html=body_html,
        out_pdf=args.out_pdf,
        out_html=args.out_html,
        skip_lint=args.skip_lint,
    )


if __name__ == "__main__":
    main()
