"""Five reference figures, one for each kind this blog uses most.

    npm run figures -- examples

Start a new figure by copying the nearest one. All data are SYNTHETIC and serve
only to demonstrate the style; captions must say so if they are reused.
"""

from pathlib import Path

import numpy as np

from research.diagrams import (
    angle, arrow, axes2d, block, canvas, connect, dimension, layer, matrix, op,
    right_angle, tensor, text, tokens,
)
from research.plotting import (
    COLOR, direct_label, figure, heatmap, ordered_colors, panel, save,
)

OUT = Path(__file__).parent / "figures"


def theory_versus_empirical(rng):
    """1. Marchenko-Pastur law against eigenvalues of one sample covariance."""
    n, p = 2000, 1000
    x = rng.standard_normal((n, p))
    eigenvalues = np.linalg.eigvalsh(x.T @ x / n)
    ratio = p / n
    lo, hi = (1 - np.sqrt(ratio)) ** 2, (1 + np.sqrt(ratio)) ** 2
    t = np.linspace(lo, hi, 500)
    law = np.sqrt((hi - t) * (t - lo)) / (2 * np.pi * ratio * t)

    fig, ax = figure(height=3.1)
    ax.hist(eigenvalues, bins=60, density=True, color=COLOR["neutral"], edgecolor=COLOR["paper"])
    ax.plot(t, law, color=COLOR["blue"])
    ax.set(xlabel=r"eigenvalue $\lambda$", ylabel="density", ylim=(0, None))
    direct_label(ax, t[150], law[150], "Marchenko–Pastur law", color=COLOR["blue"], dx=8, dy=8)
    direct_label(ax, 0.62, 0.3, "empirical spectrum", dx=0)
    save(fig, OUT / "curves.svg")


def correlation_heatmap(rng):
    """2. Correlations of synthetic activations driven by four latent factors."""
    units, samples, groups = 96, 2000, 4
    group = np.repeat(np.arange(groups), units // groups)
    loading = np.zeros((units, groups))
    loading[np.arange(units), group] = rng.uniform(0.5, 1.2, units) * rng.choice([1, 1, 1, -1], units)
    loading[:, 0] += 0.35 * (group == 2)
    activations = rng.standard_normal((samples, groups)) @ loading.T
    activations += 0.8 * rng.standard_normal((samples, units))

    fig, ax = figure(5.2, 4.3)
    heatmap(ax, np.corrcoef(activations.T), center=0, limit=1, label="correlation")
    ax.set(xlabel="unit $j$", ylabel="unit $i$", xticks=[0, 24, 48, 72, 95], yticks=[0, 24, 48, 72, 95])
    save(fig, OUT / "heatmap.png")


def multipanel(rng):
    """3. Random walks: sample paths, diffusive scaling, and the limit law."""
    steps, walkers = 1000, 5000
    walks = np.cumsum(rng.choice([-1, 1], (walkers, steps)), axis=1)
    time = np.arange(1, steps + 1)
    fig, (a, b, c) = figure("wide", 3.1, ncols=3)

    for walk, color in zip(walks[:5], ordered_colors(5)):
        a.plot(time, walk, color=color, linewidth=0.9)
    a.plot(time, 2 * np.sqrt(time), color=COLOR["inkSecondary"], linewidth=0.7, linestyle=(0, (4, 3)))
    a.plot(time, -2 * np.sqrt(time), color=COLOR["inkSecondary"], linewidth=0.7, linestyle=(0, (4, 3)))
    direct_label(a, 480, 2 * np.sqrt(480), r"$\pm 2\sqrt{t}$", color=COLOR["inkSecondary"], dx=-14, dy=11)
    a.set(xlabel="time $t$", ylabel="position $X_t$")
    panel(a, "a", "Sample paths")

    at = np.unique(np.geomspace(1, steps, 14).astype(int))
    b.plot(time, time, color=COLOR["blue"])
    b.plot(at, np.mean(walks[:, at - 1] ** 2, axis=0), "o", color=COLOR["red"], markeredgecolor=COLOR["paper"])
    b.set(xscale="log", yscale="log", xlabel="time $t$", ylabel=r"$\langle X_t^2 \rangle$")
    direct_label(b, 30, 30, "$t$, exact", color=COLOR["blue"], dx=10, dy=-8)
    direct_label(b, 4, 4, "simulation", color=COLOR["red"], dx=-31, dy=27)
    panel(b, "b", "Mean squared displacement")

    z = np.linspace(-4, 4, 300)
    c.hist(walks[:, -1] / np.sqrt(steps), bins=np.arange(-4, 4.1, 0.253), density=True,
           color=COLOR["neutral"], edgecolor=COLOR["paper"])
    c.plot(z, np.exp(-(z**2) / 2) / np.sqrt(2 * np.pi), color=COLOR["blue"])
    c.set(xlabel=r"$X_t/\sqrt{t}$ at $t=1000$", ylabel="density", ylim=(0, 0.47))
    direct_label(c, 0.9, 0.27, r"$\mathcal{N}(0,1)$", color=COLOR["blue"], dx=8, dy=6)
    panel(c, "c", "Limiting distribution")
    save(fig, OUT / "multipanel.svg")


def geometry():
    """4. Orthogonal projection of one vector onto another."""
    fig, ax = canvas(640, 250)
    o = np.array([150, 34])
    axes2d(ax, o, 192)
    direction = np.array([np.cos(np.radians(18)), np.sin(np.radians(18))])
    b = 210 * np.array([np.cos(np.radians(58)), np.sin(np.radians(58))])
    foot = (b @ direction) * direction
    ax.plot(*np.c_[o, o + 300 * direction], color=COLOR["neutral"], linewidth=0.7)
    arrow(ax, o, o + foot, color=COLOR["blue"], weight=1.4, gap=0)
    arrow(ax, o, o + b, color=COLOR["red"], weight=1.4, gap=0)
    arrow(ax, o + foot, o + b, gap=0, dashed=True)
    right_angle(ax, o + foot, (b - foot))
    angle(ax, o, 18, 58, r=34, label=r"$\theta$")
    text(ax, o + b, r"$\mathbf{x}$", color=COLOR["red"], dy=13, size=12)
    text(ax, o + foot, r"$\mathbf{P}\mathbf{x}$", color=COLOR["blue"], dx=8, dy=-14, size=12)
    text(ax, o + (foot + b) / 2, r"$\mathbf{x}-\mathbf{P}\mathbf{x}$", dx=36, dy=6, size=11)
    text(ax, o + 300 * direction, r"$\mathrm{span}(\mathbf{u})$", dx=34, dy=4, color=COLOR["inkSecondary"], size=11)
    save(fig, OUT / "geometry.svg")


def network(rng):
    """5. From tokens to a residual block, with tensor shapes."""
    fig, ax = canvas(920, 232)
    y = 122
    words = tokens(ax, 4, y - 12, ["the", "cat", "sat"], width=40, highlight=[1])
    text(ax, (words[1].center[0], y + 32), "tokens", color=COLOR["inkSecondary"], size=9)

    x = matrix(ax, 196, y - 45, rng.normal(size=(5, 3)), label=r"$\mathbf{X}$")
    arrow(ax, words[-1].right, x.left, "embed")
    dimension(ax, (x.x, x.y - 9), (x.x + x.w, x.y - 9), "$n=3$")
    text(ax, x.right, "$d$", dx=11, color=COLOR["inkSecondary"], size=10)

    heads = tensor(ax, 320, y - 36, (4, 3, 3), cell=18, label=r"$\mathbf{A}\in\mathbb{R}^{h\times n\times n}$")
    arrow(ax, (x.x + x.w + 18, y), (heads.x, y), "attend", gap=6)

    add = op(ax, (464, y))
    arrow(ax, (heads.x + heads.w, y), add.left, "mix")
    ax.plot([x.x + 27, x.x + 27, 464], [x.y - 30, 28, 28], color=COLOR["inkSecondary"], linewidth=0.7)
    arrow(ax, (464, 28), add.bottom, gap=0)
    text(ax, (372, 17), "residual stream", color=COLOR["inkSecondary"], size=9)

    first, hidden, last = (layer(ax, cx, y, n, spacing=26, label=lab, color=c) for cx, n, lab, c in (
        (552, 4, r"$\mathbf{z}$", None), (642, 6, r"$\sigma(\mathbf{W}\mathbf{z})$", COLOR["blue"]),
        (732, 4, r"$\mathbf{z}'$", None)))
    connect(ax, first, hidden)
    connect(ax, hidden, last)
    arrow(ax, add.right, (552 - 9, y))
    out = block(ax, 816, y - 16, 100, 32, "unembed")
    arrow(ax, (732 + 9, y), out.left)
    save(fig, OUT / "network.svg")


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    theory_versus_empirical(rng)
    correlation_heatmap(rng)
    multipanel(rng)
    geometry()
    network(rng)
