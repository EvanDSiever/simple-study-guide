#!/usr/bin/env python3
"""Generate standalone syntax-highlighted macOS editor window SVGs with callout annotations."""

from __future__ import annotations

import html
from pathlib import Path

CODE_PALETTE: dict[str, str] = {
    "comment": "#6b7280",
    "func": "#0550ae",
    "kw": "#7c3aed",
    "flag": "#9a3412",
    "str": "#0f766e",
    "op": "#b91c1c",
    "num": "#0369a1",
    "plain": "#1e293b",
}

CALLOUT_ACCENTS: dict[str, tuple[str, str, str]] = {
    "blue": ("#dbeafe", "#2563eb", "#1e3a8a"),
    "amber": ("#fef3c7", "#d97706", "#78350f"),
    "green": ("#dcfce7", "#16a34a", "#14532d"),
    "purple": ("#f3e8ff", "#9333ea", "#581c87"),
    "coral": ("#fee2e2", "#dc2626", "#7f1d1d"),
    "teal": ("#ccfbf1", "#0d9488", "#134e4a"),
}


def token_span(tokens: list[tuple[str, str]], target: str) -> tuple[int, int]:
    """Compute exact 0-based start/end character columns of target substring in joined tokens."""
    joined = "".join(seg for _, seg in tokens)
    idx = joined.index(target)
    return idx, idx + len(target)


def build_macos_code_svg(
    title: str,
    width: int,
    height: int,
    font_size: float,
    pad_x: float,
    lines: list[dict],
    callouts: list[dict],
) -> str:
    """Render a macOS editor window SVG with syntax tokens, highlight pills, and callout arrows."""
    char_w = font_size * 0.602
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        "  <defs>",
        '    <filter id="winShadow" x="-3%" y="-3%" width="106%" height="108%">',
        '      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.10"/>',
        "    </filter>",
    ]
    for name, (_, stroke, _) in CALLOUT_ACCENTS.items():
        parts.extend(
            [
                f'    <marker id="arr_{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
                f'      <path d="M 1 1 L 9 5 L 1 9 z" fill="{stroke}"/>',
                "    </marker>",
            ]
        )
    parts.append("  </defs>")

    # macOS light editor window frame + traffic-light title bar
    parts.extend(
        [
            f'  <rect x="4" y="4" width="{width - 8}" height="{height - 8}" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2" filter="url(#winShadow)"/>',
            f'  <path d="M 4 14 Q 4 4 14 4 L {width - 14} 4 Q {width - 4} 4 {width - 4} 14 L {width - 4} 34 L 4 34 Z" fill="#f1f5f9"/>',
            f'  <line x1="4" y1="34" x2="{width - 4}" y2="34" stroke="#e2e8f0" stroke-width="1"/>',
            '  <circle cx="22" cy="19" r="5.3" fill="#ff5f56" stroke="#e0443e" stroke-width="0.6"/>',
            '  <circle cx="40" cy="19" r="5.3" fill="#ffbd2e" stroke="#dea123" stroke-width="0.6"/>',
            '  <circle cx="58" cy="19" r="5.3" fill="#27c93f" stroke="#1aab29" stroke-width="0.6"/>',
            f'  <text x="{width / 2:.1f}" y="23" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#475569">{html.escape(title)}</text>',
        ]
    )

    gutter_x = pad_x - 10
    parts.append(
        f'  <line x1="{gutter_x:.1f}" y1="42" x2="{gutter_x:.1f}" y2="{height - 12}" stroke="#f1f5f9" stroke-width="1"/>'
    )

    # Highlight pills behind annotated spans
    for c in callouts:
        fill, stroke, _ = CALLOUT_ACCENTS[c["color"]]
        ly = c["line_y"]
        c0, c1 = c["cols"]
        hx = pad_x + c0 * char_w - 2.2
        hw = (c1 - c0) * char_w + 4.4
        hy = ly - font_size - 1.0
        hh = font_size + 4.8
        parts.append(
            f'  <rect x="{hx:.1f}" y="{hy:.1f}" width="{hw:.1f}" height="{hh:.1f}" rx="3.5" fill="{fill}" stroke="{stroke}" stroke-width="0.9"/>'
        )

    # Syntax-colored monospace tokens at exact column offsets
    mono = "Menlo, DejaVu Sans Mono, Liberation Mono, monospace"
    for idx, line in enumerate(lines, 1):
        y = line["y"]
        parts.append(
            f'  <text x="{gutter_x - 7:.1f}" y="{y:.1f}" text-anchor="end" font-family="{mono}" font-size="9.5" fill="#94a3b8">{idx}</text>'
        )
        col = 0
        for kind, seg in line["tokens"]:
            color = CODE_PALETTE.get(kind, CODE_PALETTE["plain"])
            weight = "700" if kind in ("func", "kw") else "400"
            fstyle = "italic" if kind == "comment" else "normal"
            x = pad_x + col * char_w
            safe = html.escape(seg)
            parts.append(
                f'  <text x="{x:.2f}" y="{y:.1f}" xml:space="preserve" font-family="{mono}" font-size="{font_size}" font-weight="{weight}" font-style="{fstyle}" fill="{color}">{safe}</text>'
            )
            col += len(seg)

    # Callout boxes and directional arrows
    sans = "-apple-system, BlinkMacSystemFont, Helvetica Neue, Arial, sans-serif"
    for c in callouts:
        fill, stroke, ink = CALLOUT_ACCENTS[c["color"]]
        ly = c["line_y"]
        c0, c1 = c["cols"]
        tx = pad_x + ((c0 + c1) / 2.0) * char_w
        if c["side"] == "above":
            target_y = ly - font_size - 2.0
        elif c["side"] == "below":
            target_y = ly + 4.5
        else:
            target_y = ly - 3.5

        bx, by, bw, bh = c["box"]
        if "path" in c:
            d = c["path"]
        else:
            sx = max(bx + 10, min(bx + bw - 10, tx))
            sy = by + bh if c["side"] == "above" else by
            if abs(sx - tx) < 1.5:
                d = f"M {sx:.1f} {sy:.1f} L {tx:.1f} {target_y:.1f}"
            else:
                mid_y = (sy + target_y) / 2.0
                d = f"M {sx:.1f} {sy:.1f} L {sx:.1f} {mid_y:.1f} L {tx:.1f} {mid_y:.1f} L {tx:.1f} {target_y:.1f}"

        parts.append(
            f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="#ffffff" stroke="{stroke}" stroke-width="1.2"/>'
        )
        parts.append(
            f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="{fill}" fill-opacity="0.45"/>'
        )
        parts.append(
            f'  <path d="{d}" fill="none" stroke="{stroke}" stroke-width="1.35" marker-end="url(#arr_{c["color"]})"/>'
        )

        label_lines = c["label"]
        if len(label_lines) == 1:
            parts.append(
                f'  <text x="{bx + bw / 2:.1f}" y="{by + bh / 2 + 3.8:.1f}" text-anchor="middle" font-family="{sans}" font-size="10.2" font-weight="600" fill="{ink}">{html.escape(label_lines[0])}</text>'
            )
        else:
            parts.append(
                f'  <text x="{bx + bw / 2:.1f}" y="{by + 13.5:.1f}" text-anchor="middle" font-family="{sans}" font-size="10.0" font-weight="700" fill="{ink}">{html.escape(label_lines[0])}</text>'
            )
            parts.append(
                f'  <text x="{bx + bw / 2:.1f}" y="{by + 25.5:.1f}" text-anchor="middle" font-family="{sans}" font-size="9.5" font-weight="500" fill="{ink}">{html.escape(label_lines[1])}</text>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


def save_code_card(svg_text: str, out_path: Path) -> Path:
    """Write a rendered macOS code-card SVG to disk as UTF-8."""
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg_text, encoding="utf-8")
    print(f"Saved code card: {out_path}")
    return out_path
