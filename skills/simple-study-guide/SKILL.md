---
name: simple-study-guide
description: >-
  Use when creating a beginner-friendly learning guide, conceptual explanation document,
  or study PDF on any subject using everyday round-number analogies, zero-jargon symbol
  translations, piece-by-piece formula anatomy, line-by-line worked steps and component
  lists, KaTeX LaTeX math, borderless monochrome technical diagrams, and optional editorial
  ink-and-soft-watercolor analogy comics.
---

# Simple Study Guide & PDF Authoring Skill

Produce clear, intuitive, first-principles study documents and printable PDFs that make complex math and technical systems click immediately: everyday analogies with friendly round numbers, zero assumed jargon, piece-by-piece formula breakdowns, clean line-by-line worked solutions, rendered KaTeX math, and dedicated full-page technical diagrams paired with editorial analogy comics.

## 1. Writing & Teaching Rules

1. **Concrete everyday analogy first:** Open every major concept with ONE grounded everyday physical scenario using simple, friendly round numbers (for example, painting a 100-minute room with a 4-minute padlock, or a fast chef waiting on a slow waiter) before introducing technical terms or equations.
2. **Zero assumed jargon and immediate symbol translation:** Assume zero prior domain knowledge. Translate every technical term, acronym, code identifier, and mathematical symbol into plain English on first use directly inside the analogy (for example, explaining what a variable like $p$, a stencil, a grid point, a subdomain, a halo exchange, or a collective command actually does before referencing it).
3. **Piece-by-piece formula anatomy plus story walkthrough:** Never drop an equation and move on. Immediately follow every non-trivial formula with a plain-English piece-by-piece breakdown (`anatomy` block) translating each symbol, numerator, denominator, and correction factor inside the everyday story, then walk concrete round numbers through that same story to show why the math behaves the way it does.
4. **Line-by-line worked examples and multi-part components:** Never cram worked examples, step-by-step solving solutions, multi-part numbered components (`1. ... 2. ... 3. ... 4. ...`), unit traps, or oral Q&A checks into a single truncated paragraph. Put every step or numbered item on its own clearly separated line using structured `steps` or `list` blocks.
5. **Calm continuous prose and strict punctuation:** Keep narrative explanation paragraphs calm, connected, and justified. Never use semicolons (`;`), em-dashes (`—`), en-dashes (`–`), or subheading tags (`<h2>`–`<h6>`) across prose, captions, tables, or structured boxes. Connect clauses cleanly with periods, commas, colons, parentheses, or ASCII `-`. Keep a single black `<h1>` title at the top of each text page, and end each text section with `<p class="transition">...</p>` explaining why the next visual or topic follows.

## 2. Document Structure & Typography

1. **No title page, headers, or footers:** Start directly on Page 1 with the first core section (`class="text-page first-section"`).
2. **One core topic per section:** Start every main text topic on a fresh portrait page (`<section class="text-page">...</section>`). Dense topics may flow naturally across 1 to 2 portrait pages rather than cramping definitions, formula breakdowns, or multi-step math onto a single page.
3. **Recommended macro-to-micro arc:**
   - Everyday round-number analogy + plain-English term translations + component table -> **Editorial analogy comic / technical overview diagram**
   - Core mechanism + displayed equation + `anatomy` piece-by-piece formula breakdown + `steps` worked numerical walkthrough -> **Editorial analogy comic + technical chart**
   - Multi-part failure modes or design trade-offs (`list` block) -> **Side-by-side comparison visual pages**
   - Formula survival sheet + unit traps (`steps`), annotated practice walkthroughs (`steps`), quick-reference glossary table, and oral Q&A checks (`steps`)
4. **Structured JSON block types supported natively by [scripts/study_guide_pdf.py](./scripts/study_guide_pdf.py):**
   - `{"type": "anatomy", "title": "...", "lines": [...]}`: Cool slate-tinted left-accented box (`anatomy-box`) for plain-English piece-by-piece formula breakdowns (each symbol, numerator, and denominator on its own line).
   - `{"type": "steps", "title": "...", "lines": [...]}`: Neutral left-accented box (`steps-box`) for line-by-line worked examples, step-by-step solving solutions, exam unit traps, and oral Q&A self-checks.
   - `{"type": "list", "title": "...", "items": [...]}`: Spacious separated-line box (`list-box`) for multi-part numbered components so numbered items never collapse into one dense paragraph.
5. **Typography & math rules (enforced by bundled CSS):**
   - **Font:** `League Spartan` (`12.3 pt` body, `1.55` line height, `#111827` charcoal ink, `#000000` `18 pt` bold `<h1>`).
   - **Alignment:** Full justified narrative paragraphs, captions, and transition blocks (`text-align: justify`); left-aligned clean lines inside `steps`, `anatomy`, and `list` boxes (`text-align: left`).
   - **Rendered Math (`KaTeX`):** Use `$...$` inline and `{"type": "math", "latex": "..."}` (`<div class="math-box">$$...$$</div>`) for standalone equations. Never leave raw underscore formulas (`a_1`, `v_max`) in plain text (double backslashes like `\\times` or `\\frac` inside JSON strings).
   - **Inline identifiers:** Wrap filenames, flags, or commands in `<span class="code-pill">...</span>` (soft gray pill, weight `600`). Use `<pre><code>...</code></pre>` sparingly for short illustrated snippets.

## 3. Diagram & Visual Page Rules

Pair exact quantitative technical charts with intuitive analogy comics so the reader understands *why* a concept works visually before reading numbers on a graph.

### A. Technical Diagrams (`Technical Figure N`)
1. **Dedicated full pages:** Place wide flowcharts, two-panel comparisons, or multi-trace charts inside `<div class="landscape-page">...</div>` (A4 landscape), and square/tall maps or single plots inside `<div class="portrait-visual-page">...</div>`.
2. **No enclosing frame borders:** Keep technical diagrams on an open white canvas (`ax.axis("off")` in Matplotlib) with **no outer page border** and **no inner dashed grouping borders**.
3. **Large monochrome diagram typography:** Use the helpers in [scripts/study_diagram_helpers.py](./scripts/study_diagram_helpers.py) (`League Spartan`, `stixsans` math, `18.5 pt` title, `13.5 pt` card headers, `12.0 pt` card body, `10.8 pt` arrow labels, `#111827` / `#374151` / `#f9fafb` palette).

### B. Illustrated Analogy Comics (`Visual Analogy N`)
When image generation tools are available, accompany major concept clusters with bespoke wide **16:9 landscape** analogy comics placed on dedicated `<div class="landscape-page">` pages right beside their section:
1. **Cohesive editorial comic style:** Pure crisp white background (`#FFFFFF`) with no outer page frame, thin expressive dark-charcoal ink linework, warm muted editorial pastel watercolor washes (soft slate blue, warm amber, muted sage green, gentle coral-red reserved strictly for bottlenecks or warnings).
2. **Story-faithful panels and exact numbers:** Use 2 to 4 crisp sequential panels with expressive characters, spacious legible speech bubbles, and **exact comparison numbers matching the section prose and story** (for example, showing headcount vs stopwatch time vs metric change side by side).
3. **Mandatory visual QA and image sizing:** Inspect every generated comic image via `read_file` to verify zero misspelled technical terms, zero garbled speech bubbles, and zero wrong numbers (regenerating any flawed panel/image). Optimize comics to around `1800 px` wide (crisp JPEG quality `92` or optimized PNG) so pages stay razor-sharp on A4 landscape without bloating the PDF.

## 4. Generating & Verifying the PDF

1. Generate technical diagrams via [scripts/study_diagram_helpers.py](./scripts/study_diagram_helpers.py) and any editorial analogy comics, then visually inspect every single PNG/JPG with `read_file` to confirm zero overlapping labels, zero clipped margins, and exact number/spelling accuracy.
2. Build a content spec JSON (or pass HTML fragments directly to `render_sections_spec` / `build_study_guide_pdf`) and run [scripts/study_guide_pdf.py](./scripts/study_guide_pdf.py):
   ```bash
   python3 "<SKILL_DIR>/scripts/study_guide_pdf.py" \
     --spec guide_spec.json \
     --out-pdf output/Study_Guide.pdf
   ```
   `study_guide_pdf.py` validates prose and box punctuation (`lint_prose_body`), embeds the bundled offline `League Spartan` fonts and `KaTeX` runtime, writes standalone HTML, and prints to PDF via headless Chrome/Chromium/Edge cleanly without headers or footers.
3. Visually inspect rendered pages of the generated PDF via `read_file` to verify KaTeX formulas rendered cleanly, no `steps`/`anatomy`/`list` boxes or diagrams clipped or overflowed, zero orphan transition pages appear, and all comic illustrations read clearly.
