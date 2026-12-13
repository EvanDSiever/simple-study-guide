---
name: simple-study-guide
description: >-
  Use when creating a beginner-friendly learning guide, conceptual explanation document,
  or study PDF on any subject using everyday round-number analogies, zero-jargon symbol
  translations, borderless formal/informal term tables, unbreakable color-coded containers
  with external titles, centered/bulleted worked examples, annotated macOS code windows,
  inline editorial analogy comics, and dedicated full-page colorful technical diagrams.
---

# Simple Study Guide & PDF Authoring Skill

Produce clear, intuitive, first-principles study documents and printable PDFs that make complex math, code, and technical systems click immediately: everyday analogies with friendly round numbers, zero assumed jargon, borderless formal/informal term tables, external color-coded formula and example containers, annotated macOS code windows, inline analogy comics, and dedicated full-page colorful technical diagrams.

## 1. Teaching & Writing Rules

1. **Concrete everyday analogy first:** Open every major concept with ONE grounded everyday physical scenario using simple, friendly round numbers (for example, painting a 100-minute room with a 4-minute padlock, or an airport scheduling jumbo training jets and small commuters) before introducing technical terms or formulas.
2. **Zero assumed jargon and immediate symbol translation:** Assume zero prior domain knowledge. Translate every technical term, acronym, code identifier, and mathematical symbol into plain English on first use directly inside the analogy (for example, defining what $p$, a stencil, a subdomain, a halo exchange, or `MPI_Allreduce` means before using it).
3. **Borderless Formal vs. Informal Term Tables (`terms_table`):** Whenever a section introduces important new terms, summarize them in a 3-column table (`Term` | `Formal Definition` | `Informal Definition`) built with **zero borders**, **zero cell background fills**, **bold Column 1**, and **complete grammatical sentences** in both definition columns (never fragments). Use the same borderless, bold-first-column style for 2-column quick-reference glossaries (`glossary_table`).
4. **Piece-by-piece formula anatomy plus story walkthrough:** Never drop an equation and move on. Place displayed equations in a titled `math` container (`EQUATIONS`), immediately follow with a plain-English piece-by-piece breakdown (`anatomy` / `FORMULA BREAKDOWN`) explaining each symbol, numerator, denominator, and correction term inside the everyday story, and walk round numbers through the math.
5. **Structured step-by-step worked examples (`worked_example`):** Keep worked examples clean and scannable:
   - Put every step title (`Step 1: ...`) on its own bold line — never combine the step title and the calculation on the same line.
   - Center mathematical derivations (`math` lines) underneath the step title.
   - Put wordy explanations, units, or multi-part deductions into indented bullet points (`bullets`) below the step title instead of dense paragraphs.
6. **Separated multi-part rules and checklists (`list`, `checklist`):** Never cram numbered rules (`1. ... 2. ...`), exam checklists, unit traps, or oral Q&A prompts into one truncated paragraph. Separate every item onto its own clear line inside a `list` (`KEY RULES`) or `checklist` (`EXAM CHECKLIST`) block.
7. **Calm continuous prose and strict punctuation:** Keep narrative explanation paragraphs calm, connected, and justified. Never use semicolons (`;`), em-dashes (`—`), en-dashes (`–`), or subheading tags (`<h2>`–`<h6>`) in prose, captions, tables, or containers. Join clauses cleanly with periods, commas, colons, parentheses, or ASCII `-`. Keep one black `<h1>` at the top of a text topic, and end logical topics with `<p class="transition">...</p>` explaining why the next visual or topic follows.

## 2. Containers, Spacing & External Color-Coded Titles

1. **External titles above every container:** Render every container's category badge pill (`WORKED EXAMPLE`, `EXAM SOLUTION`, `FORMULA BREAKDOWN`, `EQUATIONS`, `KEY RULES`, `EXAM CHECKLIST`) and title **outside** (directly above) the container box, rather than inside the box body.
2. **Semantic container color palette (5 distinct themes):**

| Container Block | External Badge Pill | Theme | Purpose |
| :--- | :--- | :--- | :--- |
| `worked_example` / `steps` | `WORKED EXAMPLE` / `EXAM SOLUTION` | **Green** | Step-by-step numerical derivations and practice exam walkthroughs |
| `anatomy` | `FORMULA BREAKDOWN` | **Blue** | Plain-English symbol, numerator, and denominator translations |
| `math` (with `title`) | `EQUATIONS` | **Purple** | Core formulas and scaling relationships |
| `list` | `KEY RULES` | **Teal** | Separated multi-part concepts, mechanisms, and design rules |
| `checklist` | `EXAM CHECKLIST` / `EXAM TIPS` | **Amber** | Final checks, unit traps, and high-yield exam reminders |

3. **Generous container spacing:** Leave visible breathing room between consecutive containers (`11.5 pt` top margin, `14 pt` bottom margin, enforced by `.titled-container`).
4. **Unbreakable pagination rule:** Wrap the external badge/title and its container body inside a single unbreakable element (`break-inside: avoid; page-break-inside: avoid;`). A container and its title must **never** be split across a page boundary; if there is insufficient space at the bottom of a page, move the entire titled container cleanly to the top of the next page.

## 3. Code Presentation (Standalone Annotated macOS Windows)

1. **Never wrap code in the narrative/example container style:** Differentiate code snippets and shell commands completely from the tinted container boxes.
2. **Clean macOS editor window chrome:** Present code inside a light macOS window frame with subtle shadow, red/yellow/green traffic-light buttons, centered filename header bar, and subtle line-number gutter.
3. **Prevent line wrapping:** Keep monospace font sizes compact (`9.0–10.5 pt` in annotated SVGs or `9.2 pt` with `white-space: pre` in `code` blocks) so single lines of code fit cleanly on one horizontal line without wrapping or overflowing.
4. **Syntax highlighting + visual code annotations:** For important code or CLI commands, generate standalone vector SVG code cards using [scripts/study_code_card.py](./scripts/study_code_card.py) (`build_macos_code_svg`, `token_span`) and embed via `code_card`:
   - Colorize functions, keywords, flags, strings, numbers, operators, and comments distinctly (`CODE_PALETTE`).
   - Annotate what key arguments and flags mean using translucent highlight pills behind the exact character span, paired with colored callout boxes and directional arrows (`CALLOUT_ACCENTS`) that never overlap code text.

## 4. Visual Placement & Colorful Technical Diagrams

Match the visual placement to the reader's cognitive workflow: keep intuitive comics right beside the story, and give dense quantitative diagrams room to breathe.

### A. Editorial Analogy Comics (`Visual Analogy N` — Inline)
1. **Place comics inline where relevant:** Embed Visual Analogy comics directly inside the portrait text flow using `inline_figure` (`max-height ~100–108 mm`, `break-inside: avoid`) right next to the explanation they illustrate so the reader never has to flip back and forth between pages.
2. **Cohesive editorial style & story fidelity:** Pure crisp white background (`#FFFFFF`) with no outer page frame, thin dark-charcoal ink linework, warm muted pastel watercolor washes (gentle coral-red reserved strictly for bottlenecks or warnings), 2 to 4 clear panels, and **exact comparison numbers matching the surrounding prose**.
3. **Mandatory comic QA & sizing:** Inspect every generated comic via `read_file` to verify zero misspelled terms, zero garbled speech bubbles, and exact numerical consistency (regenerating flawed images). Save around `1800 px` wide (JPEG quality `92` or optimized PNG).

### B. Colorful Technical Diagrams (`Technical Figure N` — Dedicated Full Pages)
1. **Dedicated page per technical diagram (in flow order):** Place **every** technical diagram (system blueprints, hardware hierarchies, log-log plots, scaling curves, stacked timelines, failure chains — **not comics**) on its own dedicated full page (`landscape` / `landscape_pair` A4 landscape, or `portrait_visual`) so small labels, axes, and formulas stay large and effortless to read.
2. **Preserve exact flow order:** Insert each diagram page immediately after the text section that introduces it. When a multi-part topic continues immediately after a diagram page, follow it with a continuation `"type": "text"` section (`"heading": ""` omitted) so explanation flow stays seamless without artificial page jumping.
3. **Borderless canvas & semantic color design:** Use [scripts/study_diagram_helpers.py](./scripts/study_diagram_helpers.py) (`create_canvas`, `create_plot_canvas`, `draw_color_card`, `draw_color_arrow`, `DIAGRAM_THEMES`) on an open white canvas with zero enclosing page border (`ax.axis("off")` for node diagrams, clean left/bottom `#334155` spines + `#cbd5e1` dotted gridlines for data plots):
   - Harmonize diagram colors with the document's `blue`, `purple`, `green`, `teal`, `amber`, `red`, `indigo`, `cyan`, and `slate` palettes.
   - Use **meaningful color coding**: distinct tier colors for compute/network/storage/management layers, traffic-light escalation (`green` → `amber` → `red`) for utilization or failure severity, translucent region shading (`axvspan` / `fill_between`) on Roofline and scaling plots, and color-matched arrow pills.
   - Guarantee crisp contrast: `#ffffff` text on saturated dark headers/bars (`#1d4ed8`, `#6d28d9`, `#047857`, `#0f766e`, `#b45309`, `#be123c`, `#3730a3`, `#0e7490`, `#334155`, `#2563eb`, `#0d9488`, `#e11d48`, `#059669`), and `#0f172a` dark slate text on light card bodies and warm `#f59e0b` / `#fb7185` fills.

## 5. Document Structure, Native JSON Spec & Verification

1. **No title page, headers, or footers:** Start directly on Page 1 with the first core section (`class="text-page first-section"`).
2. **Recommended learning arc per topic:** Everyday round-number analogy + inline analogy comic -> borderless `terms_table` -> dedicated full-page colorful `Technical Figure` -> mechanism `list` (`KEY RULES`) -> displayed `math` (`EQUATIONS`) + `anatomy` (`FORMULA BREAKDOWN`) + structured `worked_example` + annotated macOS `code_card` (when relevant) -> end-of-guide survival sheet, exam walkthroughs (`EXAM SOLUTION`), `glossary_table`, and `checklist` (`EXAM CHECKLIST`).
3. **Native JSON section & block types supported by [scripts/study_guide_pdf.py](./scripts/study_guide_pdf.py):**
   - **Sections:** `"text"` (`heading` optional for continuation pages, `blocks`, optional `transition`), `"landscape"`, `"landscape_pair"` (`left`, `right`, `caption`), `"portrait_visual"`.
   - **Blocks inside `"text"`:** `"paragraph"`, `"terms_table"` (`rows`), `"glossary_table"` (`rows`), `"math"` (`latex`, optional `title`, `tag`), `"anatomy"` (`title`, `lines`), `"worked_example"` (`title`, `steps` with `title`/`math`/`bullets`, optional `tag`), `"list"` (`title`, `items`), `"checklist"` (`title`, `items`), `"steps"` (`title`, `lines`), `"inline_figure"` (`image`, `caption`, `max_width`, `max_height`), `"code_card"` (`image`, `alt`), `"code"` (`code`, optional `title`), `"table"` (`headers`, `rows`, `widths`), `"raw"` (`html`).
4. **Compile & Mandatory Visual QA:**
   ```bash
   python3 "<SKILL_DIR>/scripts/study_guide_pdf.py" \
     --spec guide_spec.json \
     --out-pdf output/Study_Guide.pdf
   ```
   After compiling, audit page counts/text density with `pymupdf` and inspect rendered pages via `read_file` to verify:
   - Zero containers or external titles split or clipped across page boundaries.
   - Zero wrapped/clipped code lines inside macOS windows and zero overlapping callout labels on SVGs or charts.
   - Zero orphan transition pages (1–2 trailing lines on their own page) — tighten wording slightly on any tight page so transitions sit cleanly with their section.
   - All inline comics, dedicated landscape technical figures, borderless term tables, and KaTeX formulas render sharply.
