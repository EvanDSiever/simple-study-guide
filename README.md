# Simple Study Guide (Antigravity Plugin)

A portable Antigravity plugin (`v2.0.0`) for building intuitive, beginner-friendly PDF study guides with:
- Concrete everyday round-number analogies and inline editorial ink-and-watercolor comics
- Zero-jargon first-use symbol translations paired with borderless, transparent-cell Formal vs. Informal Term Tables (`terms_table`) and glossaries (`glossary_table`)
- External color-coded titles above unbreakable containers (`worked_example` green, `anatomy` blue, `math` purple, `list` teal, `checklist` amber) with generous vertical spacing
- Structured step-by-step worked examples (`worked_example`) with standalone step titles, centered derivations, and indented explanatory bullets
- Standalone syntax-highlighted macOS editor code windows (`study_code_card.py` SVGs and `code` blocks) with highlight pills, arrows, and non-wrapping lines
- Dedicated full-page colorful technical diagrams (`study_diagram_helpers.py`) embedded in exact explanation flow order
- Calm continuous justified prose (enforced lint for `;`, `—`, `–`, and subheadings), `League Spartan` typography, and offline `KaTeX` math

## Bundled Scripts
- `skills/simple-study-guide/scripts/study_guide_pdf.py`: Compiles JSON specs or HTML fragments into A4 portrait/landscape PDFs with embedded `League Spartan` fonts, offline `KaTeX`, borderless term tables, external-title containers, macOS code windows, and `lint_prose_body`.
- `skills/simple-study-guide/scripts/study_diagram_helpers.py`: Colorful borderless Matplotlib canvas, card, plot, and arrow helpers (`DIAGRAM_THEMES`, `create_plot_canvas`, `draw_color_card`, `draw_color_arrow`) with backward-compatible monochrome fallbacks.
- `skills/simple-study-guide/scripts/study_code_card.py`: Vector SVG generator (`build_macos_code_svg`, `token_span`) for compact, non-wrapping macOS code blocks with token highlight pills and callout arrows.

## Sync Across Devices with Git

Global Antigravity plugins live locally under `~/.gemini/config/plugins/`. To sync this plugin to another laptop, desktop, or WSL machine:

```bash
# On this machine (already initialized):
cd ~/.gemini/config/plugins/simple-study-guide
git pull

# On another machine (Linux / WSL / macOS):
mkdir -p ~/.gemini/config/plugins
git clone https://github.com/EvanDSiever/simple-study-guide.git ~/.gemini/config/plugins/simple-study-guide
# (or via SSH: git@github.com:EvanDSiever/simple-study-guide.git)
```

On Windows (PowerShell outside WSL), clone into `%USERPROFILE%\.gemini\config\plugins\simple-study-guide`.
