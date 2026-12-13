#!/usr/bin/env python3
"""Reusable colorful, borderless Matplotlib diagram helpers with bundled League Spartan fonts."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

ASSETS_FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"

DIAGRAM_THEMES: dict[str, dict[str, str]] = {
    "blue": {
        "header": "#1d4ed8",
        "body": "#eff6ff",
        "border": "#3b82f6",
        "accent": "#2563eb",
        "pill_bg": "#dbeafe",
        "pill_fg": "#1e40af",
    },
    "purple": {
        "header": "#6d28d9",
        "body": "#f5f3ff",
        "border": "#8b5cf6",
        "accent": "#7c3aed",
        "pill_bg": "#ede9fe",
        "pill_fg": "#5b21b6",
    },
    "green": {
        "header": "#047857",
        "body": "#ecfdf5",
        "border": "#10b981",
        "accent": "#059669",
        "pill_bg": "#d1fae5",
        "pill_fg": "#065f46",
    },
    "teal": {
        "header": "#0f766e",
        "body": "#f0fdfa",
        "border": "#14b8a6",
        "accent": "#0d9488",
        "pill_bg": "#ccfbf1",
        "pill_fg": "#115e59",
    },
    "amber": {
        "header": "#b45309",
        "body": "#fffbeb",
        "border": "#f59e0b",
        "accent": "#d97706",
        "pill_bg": "#fef3c7",
        "pill_fg": "#92400e",
    },
    "red": {
        "header": "#be123c",
        "body": "#fff1f2",
        "border": "#f43f5e",
        "accent": "#e11d48",
        "pill_bg": "#ffe4e6",
        "pill_fg": "#9f1239",
    },
    "indigo": {
        "header": "#3730a3",
        "body": "#eef2ff",
        "border": "#6366f1",
        "accent": "#4f46e5",
        "pill_bg": "#e0e7ff",
        "pill_fg": "#312e81",
    },
    "cyan": {
        "header": "#0e7490",
        "body": "#ecfeff",
        "border": "#06b6d4",
        "accent": "#0891b2",
        "pill_bg": "#cffafe",
        "pill_fg": "#155e75",
    },
    "slate": {
        "header": "#334155",
        "body": "#f8fafc",
        "border": "#64748b",
        "accent": "#475569",
        "pill_bg": "#e2e8f0",
        "pill_fg": "#1e293b",
    },
}


def configure_fonts(font_dir: Path = ASSETS_FONT_DIR) -> None:
    """Register bundled League Spartan font weights and set crisp typography defaults."""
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


def create_plot_canvas(
    width_in: float = 13.8,
    height_in: float = 7.8,
    dpi: int = 220,
) -> tuple[plt.Figure, plt.Axes]:
    """Create a clean chart figure with only left and bottom spines visible and subtle gridlines."""
    configure_fonts()
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=dpi)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#334155")
    ax.spines["bottom"].set_color("#334155")
    ax.spines["left"].set_linewidth(1.4)
    ax.spines["bottom"].set_linewidth(1.4)
    ax.tick_params(colors="#0f172a", labelsize=11.0)
    ax.grid(True, linestyle=":", linewidth=0.8, color="#cbd5e1", zorder=0)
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
        color="#0f172a",
    )
    if subtitle:
        ax.text(
            0.50,
            subtitle_y,
            subtitle,
            ha="center",
            va="center",
            fontsize=13.0,
            color="#475569",
        )


def draw_color_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str,
    theme: str = "blue",
    step_num: str = "",
    header_ratio: float = 0.22,
    title_size: float = 13.5,
    body_size: float = 12.0,
) -> None:
    """Draw a semantic colored card with rounded corners, solid header band, and high-contrast text."""
    pal = DIAGRAM_THEMES[theme]
    card = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.018",
        facecolor=pal["body"],
        edgecolor="none",
        zorder=2,
    )
    ax.add_patch(card)

    header_h = min(0.08, max(0.05, h * header_ratio))
    header_rect = Rectangle(
        (x, y + h - header_h),
        w,
        header_h,
        facecolor=pal["header"],
        edgecolor="none",
        zorder=2.5,
    )
    ax.add_patch(header_rect)
    header_rect.set_clip_path(card)

    border_patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.018",
        facecolor="none",
        edgecolor=pal["border"],
        linewidth=2.0,
        zorder=3.5,
    )
    ax.add_patch(border_patch)

    label = f"{step_num}. {title}" if step_num else title
    ax.text(
        x + w / 2.0,
        y + h - header_h / 2.0,
        label,
        ha="center",
        va="center",
        fontsize=title_size,
        fontweight="bold",
        color="#ffffff",
        zorder=4,
    )
    ax.text(
        x + w / 2.0,
        y + (h - header_h) / 2.0,
        body,
        ha="center",
        va="center",
        fontsize=body_size,
        color="#0f172a",
        linespacing=1.35,
        zorder=4,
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
    theme: str | None = None,
) -> None:
    """Draw a rounded block card; delegates to draw_color_card when theme is provided."""
    if theme is not None:
        draw_color_card(
            ax,
            x,
            y,
            w,
            h,
            title,
            body,
            theme=theme,
            step_num=step_num,
            header_ratio=header_ratio,
            title_size=title_size,
            body_size=body_size,
        )
        return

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


def draw_color_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str = "",
    theme: str = "slate",
    rad: float = 0.0,
    label_pos: tuple[float, float] | None = None,
    label_size: float = 10.5,
) -> None:
    """Draw a semantic colored directional arrow with an optional tinted pill label."""
    pal = DIAGRAM_THEMES[theme]
    arr = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>,head_length=8,head_width=5",
        linewidth=2.2,
        color=pal["accent"],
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
            color=pal["pill_fg"],
            bbox=dict(
                boxstyle="round,pad=0.25",
                facecolor=pal["pill_bg"],
                edgecolor=pal["border"],
                linewidth=1.0,
            ),
            zorder=6,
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
    theme: str | None = None,
) -> None:
    """Draw a directional arrow; delegates to draw_color_arrow when theme is provided."""
    if theme is not None:
        draw_color_arrow(
            ax,
            x1,
            y1,
            x2,
            y2,
            label=label,
            theme=theme,
            rad=rad,
            label_pos=label_pos,
            label_size=label_size,
        )
        return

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
