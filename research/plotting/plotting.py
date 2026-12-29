"""House style for scientific figures. Importing this module applies the theme.

    from research.plotting import COLOR, figure, save

    fig, ax = figure(height=3.2)
    ax.plot(x, y, color=COLOR["blue"])
    save(fig, HERE / "figures/name.svg")

Conventions are documented in STYLE.md.
"""

from __future__ import annotations

import json
from pathlib import Path

import cmcrameri  # noqa: F401  (registers Crameri's maps with Matplotlib as "cmc.*")
import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import CenteredNorm, ListedColormap
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

_HERE = Path(__file__).parent
_PALETTE = json.loads((_HERE / "palette.json").read_text())

COLOR: dict[str, str] = _PALETTE["color"]
SERIES: list[str] = [COLOR[name] for name in _PALETTE["categorical"]]
DIVERGING: str = _PALETTE["colormap"]["diverging"]
SEQUENTIAL: str = _PALETTE["colormap"]["sequential"]

# Page widths in inches at 96 CSS px per inch; they match --measure and --wide.
WIDTHS = {"text": 640 / 96, "wide": 920 / 96}


def use_theme() -> None:
    """Apply theme.mplstyle, the shared palette, and register `vlag`."""
    plt.style.use(_HERE / "theme.mplstyle")
    mpl.rcParams.update(
        {
            "axes.prop_cycle": mpl.cycler(color=SERIES),
            "axes.edgecolor": COLOR["inkSecondary"],
            "axes.labelcolor": COLOR["ink"],
            "axes.titlecolor": COLOR["ink"],
            "text.color": COLOR["ink"],
            "xtick.color": COLOR["inkSecondary"],
            "ytick.color": COLOR["inkSecondary"],
            "grid.color": COLOR["neutral"],
            "image.cmap": SEQUENTIAL,
        }
    )
    # seaborn's vlag (BSD-3-Clause), stored as a table to avoid depending on seaborn.
    if "vlag" not in mpl.colormaps:
        table = json.loads((_HERE / "vlag.json").read_text())
        mpl.colormaps.register(ListedColormap(table, name="vlag"))


def figure(width: str | float = "text", height: float = 3.2, **subplots):
    """`plt.subplots` at a page width: "text" (640px), "wide" (920px) or inches."""
    inches = WIDTHS[width] if isinstance(width, str) else width
    return plt.subplots(figsize=(inches, height), **subplots)


def panel(ax, letter: str, title: str = "") -> None:
    """Label a panel: a bold letter, then an optional short descriptive title."""
    label = ax.set_title(letter, fontweight="bold")
    if title:
        ax.annotate(title, (1, 0), xycoords=label, xytext=(7, 0),
                    textcoords="offset points", va="bottom")


def direct_label(ax, x, y, text, color=None, dx=5, dy=0, **kwargs) -> None:
    """Name a curve next to it, offset in points; preferred to a legend."""
    kwargs = {"va": "center", "ha": "left", "fontsize": 9} | kwargs
    ax.annotate(
        text, (x, y), xytext=(dx, dy), textcoords="offset points",
        color=color or COLOR["ink"], annotation_clip=False, **kwargs,
    )


def ordered_colors(n: int, cmap: str = SEQUENTIAL, lo=0.08, hi=0.66) -> list:
    """`n` colours for an *ordered* family of curves (dimension, time, depth).

    The pale end of the map is dropped because it disappears on the paper.
    """
    return [mpl.colormaps[cmap](v) for v in np.linspace(lo, hi, n)]


def log_ticks(axis, ticks) -> None:
    """Label a log axis (`ax.xaxis` or `ax.yaxis`) at `ticks`, as plain numbers.

    Best for ranges of up to about three decades; beyond that keep powers of ten.
    """
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_locator(NullLocator())


def heatmap(ax, values, center: float | None = None, limit: float | None = None,
            label: str = "", colorbar: bool = True, **imshow):
    """Draw a matrix. Give `center` only if the quantity has a meaningful midpoint.

    With `center`, colours are diverging and symmetric about it (`limit` fixes the
    half-range so panels are comparable). Without it they are sequential.
    """
    if center is None:
        image = ax.imshow(values, cmap=SEQUENTIAL, **imshow)
    else:
        image = ax.imshow(
            values, cmap=DIVERGING, norm=CenteredNorm(center, halfrange=limit), **imshow
        )
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    if colorbar:
        add_colorbar(image, ax, label)
    return image


def add_colorbar(image, ax, label: str = ""):
    """A slim colour bar for one axis or a list of axes."""
    bar = plt.gcf().colorbar(image, ax=ax, fraction=0.05, aspect=24, pad=0.02)
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0)
    bar.set_label(label)
    return bar


def save(fig, path: str | Path) -> None:
    """Write a figure; the suffix picks the format.

    Use .svg by default and .png for dense heatmaps or more than ~5000 marks.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata = {"Date": None} if path.suffix == ".svg" else None
    fig.savefig(path, metadata=metadata)
    plt.close(fig)
    print(f"  {path.name}  ({path.stat().st_size / 1024:.0f} kB)")


use_theme()
