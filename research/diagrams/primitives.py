"""Small, composable primitives for conceptual diagrams.

They draw on ordinary Matplotlib axes, so diagrams share the theme, the fonts
and the math typesetting of plots, and can sit beside a plot in one figure.

On a `canvas`, coordinates are CSS pixels at page size, with y pointing up.
Every primitive that draws an object returns a `Box`, whose anchors (`.left`,
`.right`, `.top`, `.bottom`, `.center`) are what arrows and labels attach to.
"""

from __future__ import annotations

from dataclasses import dataclass

import matplotlib as mpl
import numpy as np
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

from research.plotting import COLOR, DIVERGING, figure

INK, SECONDARY, NEUTRAL = COLOR["ink"], COLOR["inkSecondary"], COLOR["neutral"]
HAIR, LINE = 0.7, 1.4  # the only two stroke weights: outlines, and emphasised strokes


@dataclass(frozen=True)
class Box:
    x: float  # left edge
    y: float  # bottom edge
    w: float
    h: float

    @property
    def left(self): return (self.x, self.y + self.h / 2)
    @property
    def right(self): return (self.x + self.w, self.y + self.h / 2)
    @property
    def top(self): return (self.x + self.w / 2, self.y + self.h)
    @property
    def bottom(self): return (self.x + self.w / 2, self.y)
    @property
    def center(self): return (self.x + self.w / 2, self.y + self.h / 2)


def canvas(width: float = 640, height: float = 240):
    """An empty drawing surface measured in page pixels."""
    fig, ax = figure(width / 96, height / 96, layout="none")
    ax.set_position((0, 0, 1, 1))
    ax.set(xlim=(0, width), ylim=(0, height), aspect="equal")
    ax.axis("off")
    return fig, ax


# --- annotation -------------------------------------------------------------

def text(ax, xy, s, color=INK, size=9.5, dx=0, dy=0, **kwargs):
    """Text centred on `xy`, optionally offset. Put mathematics between $ signs."""
    kwargs = {"ha": "center", "va": "center"} | kwargs
    return ax.text(xy[0] + dx, xy[1] + dy, s, color=color, fontsize=size, **kwargs)


def arrow(ax, start, end, label=None, color=SECONDARY, weight=HAIR, bend=0.0, gap=4,
          head=True, dashed=False, label_offset=(0, 9)):
    """An arrow between two points, stopping `gap` points short of each."""
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>,head_length=4.5,head_width=1.8" if head else "-",
        connectionstyle=f"arc3,rad={bend}", shrinkA=gap, shrinkB=gap, mutation_scale=1,
        color=color, linewidth=weight, linestyle=(0, (4, 3)) if dashed else "-",
        joinstyle="miter", zorder=3,
    ))
    if label:
        mid = np.add(start, end) / 2
        text(ax, mid + np.array(label_offset), label, color=color, size=9)


def dimension(ax, start, end, label, offset=(0, -11)):
    """A dimension line with end ticks, for lengths and tensor shapes."""
    ax.annotate("", start, end, arrowprops=dict(
        arrowstyle="|-|,widthA=0.2,widthB=0.2", color=SECONDARY, linewidth=HAIR,
        shrinkA=0, shrinkB=0, mutation_scale=10))
    text(ax, np.add(start, end) / 2 + np.array(offset), label, color=SECONDARY, size=9)


# --- arrays -----------------------------------------------------------------

def matrix(ax, x, y, values, cell=18, limit=None, label=None, color=None) -> Box:
    """A grid of cells with lower-left corner (x, y).

    `values` is a 2-D array (coloured with vlag about zero) or a shape tuple
    (cells left empty, or filled with a flat `color`).
    """
    if isinstance(values, tuple):
        rows, cols = values
        faces = np.full((rows, cols), color or COLOR["paper"], dtype=object)
    else:
        values = np.atleast_2d(values)
        rows, cols = values.shape
        limit = limit or np.abs(values).max()
        rgba = mpl.colormaps[DIVERGING]((values / limit + 1) / 2)
        faces = [[mpl.colors.to_hex(c) for c in row] for row in rgba]
    for i in range(rows):
        for j in range(cols):
            ax.add_patch(Rectangle(
                (x + j * cell, y + (rows - 1 - i) * cell), cell, cell,
                facecolor=faces[i][j], edgecolor=SECONDARY, linewidth=HAIR * 0.7))
    box = Box(x, y, cols * cell, rows * cell)
    if label:
        text(ax, box.top, label, dy=12, size=11)
    return box


def vector(ax, x, y, values, cell=18, **kwargs) -> Box:
    """A column vector: a one-column `matrix`. An int gives empty cells."""
    values = (values, 1) if isinstance(values, int) else np.reshape(values, (-1, 1))
    return matrix(ax, x, y, values, cell, **kwargs)


def tensor(ax, x, y, shape, cell=14, shift=9, label=None, color=None) -> Box:
    """A 3-D array of `shape` (depth, rows, cols), drawn as offset slices."""
    depth, rows, cols = shape
    for k in reversed(range(depth)):
        matrix(ax, x + k * shift, y + k * shift, (rows, cols), cell, color=color)
    box = Box(x, y, cols * cell + (depth - 1) * shift, rows * cell + (depth - 1) * shift)
    if label:
        text(ax, box.top, label, dy=12, size=11)
    return box


def tokens(ax, x, y, words, width=46, height=24, gap=5, highlight=()) -> list[Box]:
    """A row of tokens; indices in `highlight` are outlined in blue."""
    boxes = []
    for i, word in enumerate(words):
        boxes.append(block(ax, x + i * (width + gap), y, width, height, word,
                           color=COLOR["blue"] if i in highlight else None))
    return boxes


# --- networks and computational graphs --------------------------------------

def block(ax, x, y, w, h, label="", color=None, fill=None) -> Box:
    """A labelled operation or variable. `color` marks it as the one of interest."""
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill or COLOR["paper"],
                           edgecolor=color or SECONDARY,
                           linewidth=LINE if color else HAIR, zorder=2))
    box = Box(x, y, w, h)
    text(ax, box.center, label, color=color or INK, zorder=3)
    return box


def op(ax, xy, symbol="+", r=9) -> Box:
    """A circular elementwise operation in a computational graph."""
    ax.add_patch(Circle(xy, r, facecolor=COLOR["paper"], edgecolor=SECONDARY,
                        linewidth=HAIR, zorder=2))
    text(ax, xy, f"${symbol}$", size=10, zorder=3)
    return Box(xy[0] - r, xy[1] - r, 2 * r, 2 * r)


def layer(ax, x, y, n, r=7, spacing=24, label=None, color=None) -> list[tuple]:
    """A column of `n` units centred on (x, y); returns the unit centres."""
    centres = [(x, y + (i - (n - 1) / 2) * spacing) for i in range(n)][::-1]
    for centre in centres:
        ax.add_patch(Circle(centre, r, facecolor=COLOR["paper"],
                            edgecolor=color or SECONDARY,
                            linewidth=LINE if color else HAIR, zorder=2))
    if label:
        text(ax, centres[0], label, dy=r + 13, size=11)
    return centres


def connect(ax, first, second, r=7) -> None:
    """Dense connections between two `layer`s."""
    for a in first:
        for b in second:
            ax.plot([a[0] + r, b[0] - r], [a[1], b[1]], color=NEUTRAL,
                    linewidth=HAIR, zorder=1)


# --- geometry ---------------------------------------------------------------

def axes2d(ax, origin, length=110, labels=("$x_1$", "$x_2$")) -> None:
    """Coordinate axes through `origin`."""
    ox, oy = origin
    for end, label, shift in (((ox + length, oy), labels[0], (10, 0)),
                              ((ox, oy + length), labels[1], (0, 10))):
        arrow(ax, origin, end, gap=0)
        text(ax, end, label, color=SECONDARY, size=10, dx=shift[0], dy=shift[1])


def circle(ax, centre, r, fill=None, color=SECONDARY, weight=HAIR, alpha=1.0, dashed=False):
    """A circle; with `fill`, a flat translucent disc behind its outline."""
    if fill:
        ax.add_patch(Circle(centre, r, facecolor=fill, edgecolor="none", alpha=alpha, zorder=0))
    ax.add_patch(Circle(centre, r, fill=False, edgecolor=color, linewidth=weight,
                        linestyle=(0, (4, 3)) if dashed else "-", zorder=1))


def angle(ax, origin, start, end, r=28, label=None, color=SECONDARY) -> None:
    """An arc from `start` to `end`, in degrees anticlockwise from the x axis."""
    ax.add_patch(Arc(origin, 2 * r, 2 * r, theta1=start, theta2=end, color=color,
                     linewidth=HAIR))
    if label:
        mid = np.radians((start + end) / 2)
        text(ax, np.add(origin, (r + 11) * np.array([np.cos(mid), np.sin(mid)])), label,
             color=color, size=11)


def right_angle(ax, corner, direction, size=8) -> None:
    """A right-angle mark at `corner`, opening between `direction` and its normal."""
    u = np.array(direction, float) / np.hypot(*direction)
    n = np.array([-u[1], u[0]])
    c = np.array(corner, float)
    ax.add_patch(Polygon([c + size * u, c + size * (u + n), c + size * n], closed=False,
                         fill=False, edgecolor=SECONDARY, linewidth=HAIR))
