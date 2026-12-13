#!/usr/bin/env python3
"""Render fluent-prose PDF study guides with League Spartan, offline KaTeX, and color-coded blocks."""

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

CONTAINER_THEMES: dict[str, dict[str, str]] = {
    "green": {
        "title_fg": "#047857",
        "badge_bg": "#d1fae5",
        "box_bg": "#f3faf7",
        "box_border": "#a7f3d0",
        "accent": "#059669",
    },
    "blue": {
        "title_fg": "#1d4ed8",
        "badge_bg": "#dbeafe",
        "box_bg": "#f2f6ff",
        "box_border": "#bfdbfe",
        "accent": "#2563eb",
    },
    "purple": {
        "title_fg": "#6d28d9",
        "badge_bg": "#ede9fe",
        "box_bg": "#f8f5ff",
        "box_border": "#ddd6fe",
        "accent": "#7c3aed",
    },
    "teal": {
        "title_fg": "#0f766e",
        "badge_bg": "#ccfbf1",
        "box_bg": "#f2fbfa",
        "box_border": "#99f6e4",
        "accent": "#0d9488",
    },
    "amber": {
        "title_fg": "#b45309",
        "badge_bg": "#fef3c7",
        "box_bg": "#fffbeb",
        "box_border": "#fde68a",
        "accent": "#d97706",
    },
}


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


def _resolve_img_uri(raw_ref: str, img_map: dict[str, str], base_dir: Path) -> str:
    """Resolve an image key from spec['images'] or a workspace-relative/absolute path."""
    if raw_ref in img_map:
        return img_map[raw_ref]
    p = Path(raw_ref)
    if not p.is_absolute():
        p = base_dir / p
    return img_uri(p)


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


def code_block(text: str, title: str = "snippet") -> str:
    """Wrap raw source/terminal snippet inside a compact standalone macOS editor window."""
    safe_title = html.escape(title)
    safe_code = html.escape(text)
    return (
        '<div class="macos-code-window">\n'
        '  <div class="macos-code-titlebar">\n'
        '    <span class="macos-dots">'
        '<span class="dot dot-red"></span>'
        '<span class="dot dot-yellow"></span>'
        '<span class="dot dot-green"></span>'
        "</span>\n"
        f'    <span class="macos-code-title">{safe_title}</span>\n'
        '    <span class="macos-dots-spacer"></span>\n'
        "  </div>\n"
        f"  <pre><code>{safe_code}</code></pre>\n"
        "</div>"
    )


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


def _render_borderless_table(
    headers: list[str],
    widths: list[str],
    rows: list[list[str]],
    extra_cls: str,
) -> str:
    """Render a borderless, transparent-cell table with a bold first column."""
    ths = "".join(
        f'<th style="width: {w};">{h}</th>' for h, w in zip(headers, widths)
    )
    body_rows = []
    for row in rows:
        cells = []
        for idx, cell in enumerate(row):
            cls = ' class="term-col"' if idx == 0 else ""
            cells.append(f"<td{cls}>{cell}</td>")
        body_rows.append("    <tr>" + "".join(cells) + "</tr>")
    return (
        f'<table class="borderless-table {extra_cls}">\n'
        f"  <thead>\n    <tr>{ths}</tr>\n  </thead>\n"
        f"  <tbody>\n" + "\n".join(body_rows) + "\n  </tbody>\n</table>"
    )


def _render_titled_container(tag: str, title: str, theme: str, inner_html: str) -> str:
    """Wrap an external colored title + badge pill above an unbreakable tinted box."""
    pal = CONTAINER_THEMES[theme]
    badge_html = (
        f'<span style="display: inline-block; padding: 1pt 6pt; margin-right: 6.5pt; '
        f'border-radius: 3pt; background: {pal["badge_bg"]}; color: {pal["title_fg"]}; '
        f'font-size: 8.1pt; font-weight: 700; letter-spacing: 0.35pt; vertical-align: 1pt;">{tag}</span>'
    )
    title_html = (
        f'<p style="margin: 0 0 3.5pt 0; text-align: left; font-size: 11.1pt; '
        f'font-weight: 700; color: {pal["title_fg"]}; line-height: 1.32;">{badge_html}{title}</p>'
    )
    box_html = (
        f'<div style="margin: 0; padding: 7pt 11.5pt; background: {pal["box_bg"]}; '
        f'border: 0.8pt solid {pal["box_border"]}; border-left: 3pt solid {pal["accent"]}; '
        f'border-radius: 4pt;">{inner_html}</div>'
    )
    return (
        '<div class="titled-container">\n'
        f"  {title_html}\n"
        f"  {box_html}\n"
        "</div>"
    )


def steps_box(title: str, lines: list[str], tag: str = "WORKED EXAMPLE") -> dict:
    """Create a structured line-by-line worked example or solution box."""
    return {"type": "steps", "title": title, "lines": lines, "tag": tag}


def worked_example(title: str, steps: list[dict], tag: str = "WORKED EXAMPLE") -> dict:
    """Create a worked example with separate step titles, centered math, and bullet points."""
    return {"type": "worked_example", "title": title, "steps": steps, "tag": tag}


def anatomy_box(title: str, lines: list[str], tag: str = "FORMULA BREAKDOWN") -> dict:
    """Create a plain-English piece-by-piece formula breakdown box."""
    return {"type": "anatomy", "title": title, "lines": lines, "tag": tag}


def list_box(title: str, items: list[str], tag: str = "KEY RULES") -> dict:
    """Create a spacious separated-line list box for multi-part rules or components."""
    return {"type": "list", "title": title, "items": items, "tag": tag}


def checklist_box(title: str, items: list[str], tag: str = "EXAM CHECKLIST") -> dict:
    """Create an amber hanging-indent exam checklist or oral self-check box."""
    return {"type": "checklist", "title": title, "items": items, "tag": tag}


def math_box(latex: str | list[str], title: str = "Core Equations", tag: str = "EQUATIONS") -> dict:
    """Create a purple displayed-math container with an external title."""
    return {"type": "math", "latex": latex, "title": title, "tag": tag}


def terms_table(rows: list[list[str]]) -> dict:
    """Create a borderless 3-column Term / Formal Definition / Informal Definition table."""
    return {"type": "terms_table", "rows": rows}


def glossary_table(rows: list[list[str]]) -> dict:
    """Create a borderless 2-column Quick-Reference Glossary table with bold Column 1."""
    return {"type": "glossary_table", "rows": rows}


def inline_figure(
    image: str,
    caption: str,
    max_width: str = "100%",
    max_height: str = "104mm",
    alt: str = "Visual analogy comic",
) -> dict:
    """Embed an editorial analogy comic inline inside portrait reading flow."""
    return {
        "type": "inline_figure",
        "image": image,
        "caption": caption,
        "max_width": max_width,
        "max_height": max_height,
        "alt": alt,
    }


def code_card(image: str, alt: str = "Annotated code block") -> dict:
    """Embed a standalone annotated macOS code-window SVG outside callout boxes."""
    return {"type": "code_card", "image": image, "alt": alt}


def _render_worked_example(block: dict) -> str:
    tag = block.get("tag", "WORKED EXAMPLE")
    title = block.get("title", "Worked Example")
    steps = block.get("steps", [])
    step_blocks: list[str] = []
    for idx, step in enumerate(steps):
        mb = "0" if idx == len(steps) - 1 else "5pt"
        inner: list[str] = [
            f'<p style="margin: 0 0 2pt 0; text-align: left; font-size: 10.9pt; font-weight: 700; color: #064e3b;">{step["title"]}</p>'
        ]
        for expr in step.get("math", []):
            inner.append(
                f'<p style="margin: 1pt 10pt 2.2pt 10pt; text-align: center; font-size: 11pt; line-height: 1.44; color: #0f172a;">{expr}</p>'
            )
        bullets = step.get("bullets", [])
        if bullets:
            lis = "".join(
                f'<li style="margin: 0 0 2pt 0; text-align: left; font-size: 10.7pt; line-height: 1.44; color: #1f2937;">{b}</li>'
                for b in bullets
            )
            inner.append(
                f'<ul style="margin: 1.5pt 0 2.5pt 18pt; padding: 0; list-style-type: disc;">{lis}</ul>'
            )
        step_blocks.append(f'<div style="margin: 0 0 {mb} 0;">' + "\n".join(inner) + "</div>")
    return _render_titled_container(tag, title, "green", "\n".join(step_blocks))


def _render_checklist(block: dict) -> str:
    tag = block.get("tag", "EXAM CHECKLIST")
    title = block.get("title", "Exam Checklist")
    items = block.get("items", [])
    rows_html = []
    for i, item in enumerate(items):
        mb = "0" if i == len(items) - 1 else "3.4pt"
        rows_html.append(
            f'<p style="margin: 0 0 {mb} 0; padding-left: 16pt; text-indent: -16pt; '
            f'text-align: left; font-size: 10.9pt; line-height: 1.44; color: #111827;">{item}</p>'
        )
    return _render_titled_container(tag, title, "amber", "\n".join(rows_html))


def _render_lines_container(block: dict, default_tag: str, theme: str, item_gap: str = "3.4pt") -> str:
    tag = block.get("tag", default_tag)
    title = block.get("title", "")
    lines = block.get("lines") if "lines" in block else block.get("items", [])
    rows_html = []
    for i, line in enumerate(lines):
        mb = "0" if i == len(lines) - 1 else item_gap
        rows_html.append(
            f'<p style="margin: 0 0 {mb} 0; text-align: left; font-size: 11.0pt; line-height: 1.46; color: #0f172a;">{line}</p>'
        )
    return _render_titled_container(tag, title, theme, "\n".join(rows_html))


def _render_math_container(block: dict) -> str:
    raw = block["latex"]
    exprs = raw if isinstance(raw, list) else [raw]
    inner = "\n".join(
        f'<div style="text-align: center; padding: 2pt 0; margin: 2pt 0;">$${expr}$$</div>'
        for expr in exprs
    )
    title = block.get("title")
    if title:
        tag = block.get("tag", "EQUATIONS")
        return _render_titled_container(tag, title, "purple", inner)
    return f'<div class="math-box">\n{inner}\n</div>'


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
                inner: list[str] = []
                heading = sec.get("heading", "")
                if heading:
                    inner.append(f"<h1>{heading}</h1>")
                for block in sec.get("blocks", []):
                    btype = block.get("type", "paragraph")
                    if btype == "paragraph":
                        inner.append(f"<p>\n{block['html']}\n</p>")
                    elif btype == "math":
                        inner.append(_render_math_container(block))
                    elif btype == "code":
                        inner.append(code_block(block["code"], title=block.get("title", "snippet")))
                    elif btype == "code_card":
                        uri = _resolve_img_uri(block["image"], img_map, base_dir)
                        alt = html.escape(block.get("alt", "Annotated code block"))
                        inner.append(
                            '<div class="code-card-wrap">'
                            f'<img src="{uri}" class="code-card-img" alt="{alt}" />'
                            "</div>"
                        )
                    elif btype == "inline_figure":
                        uri = _resolve_img_uri(block["image"], img_map, base_dir)
                        alt = html.escape(block.get("alt", "Visual analogy comic"))
                        mw = block.get("max_width", "100%")
                        mh = block.get("max_height", "104mm")
                        inner.append(
                            '<figure class="inline-figure">'
                            f'<img src="{uri}" style="max-width: {mw}; max-height: {mh};" class="inline-figure-img" alt="{alt}" />'
                            f'<figcaption class="inline-caption">{block["caption"]}</figcaption>'
                            "</figure>"
                        )
                    elif btype == "table":
                        inner.append(_render_table(block))
                    elif btype == "terms_table":
                        inner.append(
                            _render_borderless_table(
                                ["Term", "Formal Definition", "Informal Definition"],
                                ["21%", "41%", "38%"],
                                block["rows"],
                                "terms-table",
                            )
                        )
                    elif btype == "glossary_table":
                        inner.append(
                            _render_borderless_table(
                                ["Term", "Plain-English Summary &amp; Exam Takeaway"],
                                ["26%", "74%"],
                                block["rows"],
                                "glossary-table",
                            )
                        )
                    elif btype == "worked_example":
                        inner.append(_render_worked_example(block))
                    elif btype == "checklist":
                        inner.append(_render_checklist(block))
                    elif btype == "steps":
                        inner.append(_render_lines_container(block, "WORKED EXAMPLE", "green", item_gap="3.2pt"))
                    elif btype == "anatomy":
                        inner.append(_render_lines_container(block, "FORMULA BREAKDOWN", "blue", item_gap="3.2pt"))
                    elif btype == "list":
                        inner.append(_render_lines_container(block, "KEY RULES", "teal", item_gap="4.5pt"))
                    elif btype == "raw":
                        inner.append(block["html"])
                if sec.get("transition"):
                    inner.append(f'<p class="transition">\n{sec["transition"]}\n</p>')
                chunks.append(f'<section class="{cls}">\n' + "\n\n".join(inner) + "\n</section>")
            elif stype in ("landscape", "portrait_visual"):
                uri = _resolve_img_uri(sec["image"], img_map, base_dir)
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
                    uri = _resolve_img_uri(item["image"], img_map, base_dir)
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
  margin-top: 9pt;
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

.titled-container {{
  margin: 11.5pt 0 14pt 0;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.math-box {{
  margin: 11.5pt 0 14pt 0;
  padding: 7pt 11.5pt;
  background: #f8f5ff;
  border: 0.8pt solid #ddd6fe;
  border-left: 3pt solid #7c3aed;
  border-radius: 4pt;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.structured-box {{
  margin: 11.5pt 0 14pt 0;
  padding: 7pt 11.5pt;
  border-radius: 4pt;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.katex {{
  font-size: 1.03em;
  color: #000000;
  white-space: nowrap;
}}

.macos-code-window {{
  margin: 10pt 0 12pt 0;
  border: 0.8pt solid #cbd5e1;
  border-radius: 7pt;
  background: #ffffff;
  overflow: hidden;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.macos-code-titlebar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4.5pt 9pt;
  background: #f1f5f9;
  border-bottom: 0.7pt solid #e2e8f0;
}}

.macos-dots {{
  display: inline-flex;
  align-items: center;
  gap: 4.5pt;
  width: 36pt;
}}

.macos-dots-spacer {{
  width: 36pt;
}}

.dot {{
  display: inline-block;
  width: 7pt;
  height: 7pt;
  border-radius: 50%;
}}

.dot-red {{ background: #ff5f56; border: 0.4pt solid #e0443e; }}
.dot-yellow {{ background: #ffbd2e; border: 0.4pt solid #dea123; }}
.dot-green {{ background: #27c93f; border: 0.4pt solid #1aab29; }}

.macos-code-title {{
  font-size: 8.6pt;
  font-weight: 600;
  color: #475569;
  line-height: 1.2;
}}

.macos-code-window pre {{
  margin: 0;
  padding: 7pt 10pt;
  background: #ffffff;
  border: none;
  border-radius: 0;
  font-family: 'Menlo', 'DejaVu Sans Mono', 'Liberation Mono', monospace;
  font-size: 9.2pt;
  line-height: 1.48;
  color: #1e293b;
  white-space: pre;
  overflow-x: hidden;
}}

pre {{
  margin: 10pt 0 12pt 0;
  padding: 7pt 10pt;
  background: #ffffff;
  border: 0.8pt solid #cbd5e1;
  border-radius: 6pt;
  font-family: 'Menlo', 'DejaVu Sans Mono', 'Liberation Mono', monospace;
  font-size: 9.2pt;
  line-height: 1.48;
  color: #1e293b;
  white-space: pre;
  overflow-x: hidden;
  break-inside: avoid;
  page-break-inside: avoid;
}}

pre code {{
  font-family: inherit;
  font-size: inherit;
  line-height: inherit;
}}

.code-card-wrap {{
  margin: 10pt 0 12pt 0;
  padding: 0;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.code-card-img {{
  display: block;
  margin: 0 auto;
  width: 100%;
  height: auto;
  border: none;
}}

.inline-figure {{
  margin: 10pt 0 14pt 0;
  padding: 0;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.inline-figure-img {{
  display: block;
  margin: 0 auto;
  width: auto;
  height: auto;
  border: none;
}}

.inline-caption {{
  margin: 4pt 0 0 0;
  font-size: 9.7pt;
  line-height: 1.38;
  color: #374151;
  text-align: left;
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

table.borderless-table {{
  width: 100%;
  border-collapse: collapse;
  margin: 10pt 0 14pt 0;
  font-size: 10.4pt;
  border: none;
  background: transparent;
}}

table.borderless-table.glossary-table {{
  margin: 6pt 0 14pt 0;
  font-size: 10.1pt;
}}

table.borderless-table th,
table.borderless-table td,
table.borderless-table tbody tr:nth-child(even) td {{
  border: none;
  background: transparent;
  vertical-align: top;
  text-align: left;
}}

table.borderless-table th {{
  padding: 3pt 10pt 5pt 0;
  font-weight: 700;
  color: #000000;
  vertical-align: bottom;
}}

table.borderless-table th:last-child,
table.borderless-table td:last-child {{
  padding-right: 0;
}}

table.borderless-table td {{
  padding: 3.5pt 10pt 3.5pt 0;
  font-weight: 400;
  color: #111827;
  line-height: 1.42;
}}

table.borderless-table.glossary-table td {{
  padding: 2.2pt 10pt 2.2pt 0;
  line-height: 1.38;
}}

table.borderless-table td.term-col {{
  font-weight: 700;
  color: #000000;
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
