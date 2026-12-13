# Simple Study Guide (Antigravity Plugin)

A portable Antigravity plugin for building intuitive, beginner-friendly PDF study guides with:
- Concrete everyday round-number analogies before introducing technical jargon or formulas
- Zero-jargon symbol and term translations directly inside the story on first use
- Piece-by-piece plain-English formula anatomy boxes (`anatomy`) paired with story walkthroughs
- Separate line-by-line worked examples (`steps`) and separated multi-part component lists (`list`)
- Calm continuous prose (no semicolons, em-dashes, en-dashes, or subheading clutter)
- `League Spartan` typography and offline `KaTeX` LaTeX math
- Borderless monochrome technical diagrams paired with optional editorial ink-and-watercolor analogy comics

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
