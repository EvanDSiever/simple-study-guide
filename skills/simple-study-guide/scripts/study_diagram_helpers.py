#!/usr/bin/env python3
"""Reusable monochrome, borderless Matplotlib diagram helpers with bundled League Spartan fonts."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ASSETS_FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"


def configure_fonts(font_dir: Path = ASSETS_FONT_DIR) -> None:
    """Register bundled League Spartan font weights and set calm monochrome typography defaults."""
    for otf in sorted(font_dir.glob("*.otf")):
        font_manager.fontManager.addfont(str(otf))
    plt.rcParams["font.family"] = "League Spartan"
    plt.rcParams["mathtext.fontset"] = "stixsans"


def create_canvas(
    width_in: float = 14.4,
    height_in: float = 8.4,
    dpi: int = 220,
    xlim: tuple[float, float] = (0.0, 1.0),
    ylim: tuple[float, float] = (0.0, 1.0),
) -> tuple[plt.Figure, plt.Axes]:
    """Create an open, borderless white canvas sized cleanly for landscape or portrait pages."""
    configure_fonts()
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=dpi)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def draw_title(
    ax: plt.Axes,
    title: str,
    subtitle: str = "",
    title_y: float = 0.95,
    subtitle_y: float = 0.898,
) -> None:
    """Render clean diagram header and optional subtitle with zero enclosing frame."""
    ax.text(
        0.50,
        title_y,
        title,
        ha="center",
        va="center",
        fontsize=18.5,
        fontweight="bold",
        color="#111827",
    )
    if subtitle:
        ax.text(
            0.50,
            subtitle_y,
            subtitle,
            ha="center",
            va="center",
            fontsize=13.0,
            color="#374151",
        )


def draw_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str,
    step_num: str = "",
    fill: str = "#ffffff",
    border: str = "#111827",
    header_ratio: float = 0.22,
    title_size: float = 13.5,
    body_size: float = 12.0,
) -> None:
    """Draw a rounded monochrome block card with proportional header divider and readable font."""
    card = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.018",
        facecolor=fill,
        edgecolor=border,
        linewidth=1.8,
        zorder=2,
    )
    ax.add_patch(card)

    header_h = min(0.08, max(0.05, h * header_ratio))
    ax.plot([x, x + w], [y + h - header_h, y + h - header_h], color=border, linewidth=1.2, zorder=3)

    label = f"{step_num}. {title}" if step_num else title
    ax.text(
        x + w / 2.0,
        y + h - header_h / 2.0,
        label,
        ha="center",
        va="center",
        fontsize=title_size,
        fontweight="bold",
        color="#111827",
        zorder=4,
    )
    ax.text(
        x + w / 2.0,
        y + (h - header_h) / 2.0,
        body,
        ha="center",
        va="center",
        fontsize=body_size,
        color="#1f2937",
        linespacing=1.35,
        zorder=4,
    )


def draw_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str = "",
    rad: float = 0.0,
    label_pos: tuple[float, float] | None = None,
    label_size: float = 10.8,
) -> None:
    """Draw a dark directional arrow with an optional high-contrast pill label."""
    arr = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=8,head_width=5",
        linewidth=2.0,
        color="#111827",
        zorder=5,
    )
    ax.add_patch(arr)
    if label:
        mx, my = label_pos if label_pos is not None else ((x1 + x2) / 2.0, (y1 + y2) / 2.0)
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            fontsize=label_size,
            fontweight="bold",
            color="#111827",
            bbox=dict(
                boxstyle="round,pad=0.25",
                facecolor="#ffffff",
                edgecolor="#4b5563",
                linewidth=0.9,
            ),
            zorder=6,
        )


def save_clean_figure(fig: plt.Figure, out_path: Path, pad_inches: float = 0.14) -> Path:
    """Save a borderless transparent-free white PNG ready for full-page PDF embedding."""
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor="#ffffff", bbox_inches="tight", pad_inches=pad_inches)
    plt.close(fig)
    print(f"Saved diagram: {out_path}")
    return out_path
