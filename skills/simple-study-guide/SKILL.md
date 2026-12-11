---
name: simple-study-guide
description: >-
  Use when creating a beginner-friendly learning guide, conceptual explanation document,
  or study PDF on any subject using simple vocabulary, everyday analogies, concrete worked
  examples, fluent justified prose, KaTeX LaTeX math, and borderless monochrome diagrams.
---

# Simple Study Guide & PDF Authoring Skill

Produce clear, calm, first-principles study documents and printable PDFs modeled on an accessible textbook-free style: simple language, smooth transitions between concepts, rendered math, and full-page readable diagrams.

## 1. Writing & Teaching Rules

1. **Start from zero assumed knowledge:** Begin the topic with basic everyday context before naming technical tools or terminology (for example, explain what problem a system solves using a physical analogy first).
2. **Keep vocabulary simple:** Prefer short, everyday words over dense academic jargon. Whenever a technical acronym, symbol, or filename must appear, explain what it stands for and what it does in plain language on first mention.
3. **Follow concepts with concrete worked examples:** Right after stating a formula or abstract rule, plug in real numbers and walk through the arithmetic step by step so the reader immediately sees why it works.
4. **Write fluent continuous prose:**
   - Organize ideas as connected paragraphs rather than bulleted notes inside narrative explanations.
   - **Never use semicolons (`;`), em-dashes (`—`), or en-dashes (`–`)** in body prose or captions. Connect clauses cleanly with commas, parentheses, or separate sentences.
   - **Do not use subheadings (`<h2>`–`<h6>`) or bottom underlines under headings.** Keep a single black `<h1>` title at the top of each text page.
   - **Always bridge cleanly:** End every text page with `<p class="transition">...</p>` explaining why the next page or visual comes next.

## 2. Document Structure & Typography

1. **No title page, headers, or footers:** Start directly on Page 1 with the first core section (`class="text-page first-section"`).
2. **One core topic per page:** Wrap every main text topic in `<section class="text-page">...</section>` so each starts on a fresh portrait page.
3. **Recommended macro-to-micro arc:**
   - Core foundation / why the topic matters -> Component overview table -> **Visual overview diagram page**
   - Core mechanism / equations + worked numerical example -> **Visual diagram page**
   - Design choices / deeper cases / code or workflow -> **Side-by-side visual or chart pages**
   - Results / key takeaways table + quick-reference glossary and oral Q&A checks
4. **Formatting rules (enforced by bundled CSS):**
   - **Font:** `League Spartan` (`12.3 pt` body, `1.55` line height, `#111827` charcoal ink, `#000000` `18 pt` bold `<h1>`).
   - **Alignment:** Full justified paragraphs, captions, and transition blocks (`text-align: justify`).
   - **Rendered Math (`KaTeX`):** Use `$...$` inline and `<div class="math-box">$$...$$</div>` for standalone equations. Never leave raw underscore formulas (`a_1`, `v_max`) in plain text (double backslashes like `\\times` or `\\frac` inside JSON strings).
   - **Inline identifiers:** Wrap filenames, flags, or symbols in `<span class="code-pill">...</span>` (soft gray pill, weight `600`). Use `<pre><code>...</code></pre>` sparingly for short illustrated snippets.

## 3. Diagram & Visual Page Rules

1. **Dedicated full pages for visuals:** Place wide flowcharts, two-panel comparisons, or multi-trace charts inside `<div class="landscape-page">...</div>` (A4 landscape), and square/tall maps or single plots inside `<div class="portrait-visual-page">...</div>`.
2. **No enclosing frame borders:** Keep diagrams on an open white canvas (`ax.axis("off")` in Matplotlib) with **no outer page border** and **no inner dashed grouping borders**.
3. **Large monochrome diagram typography:** Use the helpers in [scripts/study_diagram_helpers.py](./scripts/study_diagram_helpers.py) (`League Spartan`, `stixsans` math, `18.5 pt` title, `13.5 pt` card headers, `12.0 pt` card body, `10.8 pt` arrow labels, `#111827` / `#374151` / `#f9fafb` palette).

## 4. Generating & Verifying the PDF

1. Generate any required diagrams into PNGs via [scripts/study_diagram_helpers.py](./scripts/study_diagram_helpers.py) and inspect each PNG visually with `read_file` to verify zero overlapping labels or clipped margins.
2. Build a content spec JSON (or pass HTML fragments directly to the Python API) and run [scripts/study_guide_pdf.py](./scripts/study_guide_pdf.py):
   ```bash
   python3 "<SKILL_DIR>/scripts/study_guide_pdf.py" \
     --spec guide_spec.json \
     --out-pdf output/Study_Guide.pdf
   ```
   `study_guide_pdf.py` validates prose punctuation (`lint_prose_body`), embeds the bundled offline `League Spartan` fonts and `KaTeX` runtime, writes standalone HTML, and prints to PDF via headless Chrome/Chromium/Edge cleanly without headers or footers.
3. Inspect the generated PDF via `read_file` (or rendered pages) to verify formulas rendered cleanly, no diagrams clipped, and pages flow cleanly.
