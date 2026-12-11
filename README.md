# Simple Study Guide (Antigravity Plugin)

A portable Antigravity plugin for building beginner-friendly, monochrome PDF study guides with:
- Ground-zero, simple-vocabulary explanations and worked numerical examples
- Fluent justified prose (no semicolons, em-dashes, en-dashes, or subheading clutter)
- `League Spartan` typography and offline `KaTeX` LaTeX math
- Clean borderless monochrome diagrams rendered onto dedicated landscape or portrait pages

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
