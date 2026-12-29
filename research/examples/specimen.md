---
title: Style specimen
description: Every element of the publishing system on one page, written in plain Markdown. This draft is visible only on the development server.
date: 2026-12-28
---

This page is a reference and a visual test. Its figures come from `research/examples/figures.py`, and all of their data are synthetic.

## Mathematics

Inline mathematics such as $\norm{\mathbf{x}}^2 = \sum_i x_i^2$ sits on the baseline of the text. A display equation is numbered when it has a label:

$$
\hat{\beta} = \argmin_{\beta \in \R^p} \; \norm{\mathbf{y} - \mathbf{X}\beta}^2 + \lambda \norm{\beta}^2
= (\mathbf{X}\T\mathbf{X} + \lambda \mathbf{I})^{-1} \mathbf{X}\T \mathbf{y}.
\label{eq:ridge}
$$

Refer to it as @eq:ridge. An unlabelled equation can be written on one line:

$$\E[\hat{\beta}] = (\mathbf{X}\T\mathbf{X} + \lambda \mathbf{I})^{-1}\mathbf{X}\T\mathbf{X}\,\beta$$

Aligned equations carry one number:

$$
\begin{aligned}
\Var(X) &= \E\big[(X - \E X)^2\big] \\
        &= \E[X^2] - (\E X)^2.
\end{aligned}
\label{eq:variance}
$$

## Environments

:::definition[Positive definite]{#def:pd}
A symmetric matrix $\mathbf{A}$ is *positive definite* if $\mathbf{x}\T\mathbf{A}\mathbf{x} > 0$ for all $\mathbf{x} \neq \mathbf{0}$.
:::

:::lemma{#lem:ridge}
For $\lambda > 0$ the matrix in @eq:ridge is positive definite in the sense of @def:pd, hence invertible.
:::

:::proof
For $\mathbf{x} \neq \mathbf{0}$, $\mathbf{x}\T(\mathbf{X}\T\mathbf{X} + \lambda\mathbf{I})\mathbf{x} = \norm{\mathbf{X}\mathbf{x}}^2 + \lambda\norm{\mathbf{x}}^2 > 0$.
:::

:::remark
A remark or an example is set without a rule, because it interrupts the argument less.
:::

## Text, lists and tables

A paragraph may cite a source [@hoerl1970, p. 55], or refer to an author in the text, as in @hoerl1970. It may carry a footnote,[^note] and it may point to another section, here @sec:environments. A ratio such as a:b is left alone.

[^note]: Notes are collected at the end of the page.

1. Ordered lists are for sequences.
2. Unordered lists are for sets:
   - with *emphasis* for terms being introduced,
   - and **bold** almost never.

> A quotation is set in the secondary ink with a hairline to its left.

:::table{#tbl:maps}
| Quantity | Midpoint | Colormap |
| --- | --- | --- |
| Correlation, signed weight | $0$ | `vlag` |
| Density, loss, probability | none | `cmc.batlow` |

**Colormaps by kind of quantity.** A table takes its caption above.
:::

## Code

```python
def ridge(X, y, lam=1.0):
    """Closed-form ridge regression."""
    p = X.shape[1]  # number of features
    return np.linalg.solve(X.T @ X + lam * np.eye(p), X.T @ y)
```

## Figures

:::figure{#fig:curves}
![Histogram of eigenvalues with a smooth theoretical curve on top.](./figures/curves.svg)

**Theory against simulation.** Eigenvalues of the sample covariance of 2000 synthetic Gaussian vectors in 1000 dimensions, with the Marchenko–Pastur law.
:::

:::figure{#fig:heatmap}
![Correlation matrix with four blocks.](./figures/heatmap.png)

**A diverging colormap has a meaningful midpoint.** Correlations between 96 synthetic units driven by four latent factors.
:::

:::figure{#fig:multipanel .wide}
![Three panels: random walk paths, mean squared displacement, and the limiting distribution.](./figures/multipanel.svg)

**A multipanel figure.** Simulated simple random walks. **a**, Five of 5000 paths. **b**, The mean squared displacement grows linearly. **c**, The rescaled endpoint is approximately Gaussian.
:::

:::figure{#fig:geometry}
![A vector x projected orthogonally onto the line spanned by u.](./figures/geometry.svg)

**A geometric illustration.** The projection $\mathbf{P}\mathbf{x}$ is the point of $\mathrm{span}(\mathbf{u})$ closest to $\mathbf{x}$.
:::

:::figure{#fig:network .wide}
![Tokens are embedded in a matrix, combined by attention, added to a residual stream, and passed through a small network.](./figures/network.svg)

**A tensor and network diagram.** A schematic residual block. Cell colours are random values shown with `vlag`.
:::
