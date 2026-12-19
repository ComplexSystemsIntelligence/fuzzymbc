# SPDX-License-Identifier: MIT
# Copyright (c) 2026 János Abonyi
"""Plotting helpers with the visual identity shared by the ComplexSystemsIntelligence packages.

Colors: the Okabe–Ito color-blind-safe palette (``PALETTE``, same order as
in :mod:`fuzzyclust.plotting`); the reference signal is drawn in gray, the
constraints dashed. Every figure built from simulated data can be tagged
with :func:`tag_data_source`, so that measured and simulated results are
never confused.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

__all__ = ["PALETTE", "PANNON_BLUE", "plot_memberships", "plot_surface", "plot_closed_loop",
           "plot_mmf_partition", "tag_data_source", "plot_prediction"]

#: Okabe–Ito color-blind-safe palette, fixed assignment order.
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#F0E442", "#000000"]
PANNON_BLUE = "#285780"
REF = "#7f7f7f"


def _ax(ax):
    return plt.gca() if ax is None else ax


def tag_data_source(ax, measured: bool, loc="upper right"):
    """Write "measured data" or "simulated data" in a corner of the axes."""
    txt = "measured data" if measured else "simulated data"
    x, ha = (0.99, "right") if "right" in loc else (0.01, "left")
    y, va = (0.97, "top") if "upper" in loc else (0.03, "bottom")
    text = ax.text2D if hasattr(ax, "text2D") else ax.text
    text(x, y, txt, transform=ax.transAxes, ha=ha, va=va, fontsize=7, color="#555555",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbbbbb", lw=0.5))


def plot_memberships(partition, x=None, ax=None, labels=True, title=None):
    """Membership functions of a :class:`~fuzzymbc.membership.Partition`."""
    ax = _ax(ax)
    cores = partition.cores
    if x is None:
        span = np.ptp(cores) if len(cores) > 1 else 1.0
        x = np.linspace(cores.min() - 0.1 * span, cores.max() + 0.1 * span, 500)
    M = partition.membership(x)
    for j in range(M.shape[1]):
        ax.plot(x, M[:, j], color=PALETTE[j % len(PALETTE)], lw=1.4)
        if labels and partition[j].label:
            ax.text(cores[j], 1.04, partition[j].label, ha="center", va="bottom", fontsize=8)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("membership")
    if partition.name:
        ax.set_xlabel(partition.name)
    if title:
        ax.set_title(title)
    return ax


def plot_surface(f, xlim, ylim, ax=None, n=40, data=None, xlabel="", ylabel="", zlabel="", cmap="Blues"):
    """Surface of a two-input function ``f(X) -> y`` (e.g. ``model.predict``)."""
    if ax is None:
        ax = plt.figure().add_subplot(projection="3d")
    g1, g2 = np.meshgrid(np.linspace(*xlim, n), np.linspace(*ylim, n))
    Z = np.asarray(f(np.column_stack([g1.ravel(), g2.ravel()]))).reshape(g1.shape)
    ax.plot_surface(g1, g2, Z, cmap=cmap, edgecolor=PANNON_BLUE, lw=0.2, alpha=0.85, rstride=2, cstride=2)
    if data is not None:
        ax.scatter(*np.asarray(data).T, s=3, color=PALETTE[1])
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_zlabel(zlabel)
    return ax


def plot_prediction(t, y, predictions: dict, ax=None, ylabel="y", xlabel="time"):
    """Measured output and model predictions (one line per entry of ``predictions``)."""
    ax = _ax(ax)
    ax.plot(t, y, color="black", lw=1.0, label="process")
    for j, (name, p) in enumerate(predictions.items()):
        ax.plot(t, p, color=PALETTE[j % len(PALETTE)], lw=1.0, ls=["--", "-.", ":", "-"][j % 4], label=name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(fontsize=8, frameon=False)
    return ax


def plot_closed_loop(results, output_names=None, input_names=None, time_unit="", u_limits=None, measured=False,
                     axes=None, figsize=None):
    """Outputs (with references) and inputs of one or more :class:`~fuzzymbc.control.ClosedLoopResult`."""
    results = results if isinstance(results, (list, tuple)) else [results]
    q = results[0].y.shape[1]
    m = results[0].u.shape[1]
    if axes is None:
        fig, axes = plt.subplots(q + m, 1, figsize=figsize or (8, 1.9 * (q + m) + 0.4), sharex=True)
    axes = np.atleast_1d(axes)
    for o in range(q):
        ax = axes[o]
        ax.step(results[0].t, results[0].r[:, o], where="post", color=REF, lw=1.0, label="reference")
        for j, res in enumerate(results):
            ax.step(res.t, res.y[:, o], where="post", color=PALETTE[j % len(PALETTE)], lw=1.1,
                    label=res.label or f"run {j + 1}", zorder=3 + len(results) - j)
        ax.set_ylabel(output_names[o] if output_names else f"y{o + 1}")
    for i in range(m):
        ax = axes[q + i]
        for j, res in enumerate(results):
            ax.step(res.t, res.u[:, i], where="post", color=PALETTE[j % len(PALETTE)], lw=1.0,
                    zorder=3 + len(results) - j)
        if u_limits is not None:
            for v in np.atleast_1d(u_limits[i] if np.ndim(u_limits) > 1 else u_limits):
                ax.axhline(v, color=REF, ls="--", lw=0.7)
        ax.set_ylabel(input_names[i] if input_names else f"u{i + 1}")
    axes[-1].set_xlabel(f"time [{time_unit}]" if time_unit else "time")
    axes[0].legend(fontsize=8, frameon=False, ncol=min(len(results) + 1, 4), loc="lower left",
                   bbox_to_anchor=(0.0, 1.0), borderaxespad=0.2)
    tag_data_source(axes[0], measured)
    return axes


def plot_mmf_partition(model, ax=None, steady_state=None, highlight=None, data=None, xlabel="", ylabel=""):
    """Delaunay partition of a 2-D :class:`~fuzzymbc.mmf.MMFModel` (simplices, nodes, optional steady-state curve).

    ``highlight`` is a boolean mask of simplices to fill (e.g. the stable ones).
    """
    ax = _ax(ax)
    N = model.nodes_
    for s, tri in enumerate(model.simplices_):
        P = N[np.r_[tri, tri[0]]]
        if highlight is not None and highlight[s]:
            ax.fill(P[:, 0], P[:, 1], color=PALETTE[2], alpha=0.25, lw=0)
        ax.plot(P[:, 0], P[:, 1], color=PANNON_BLUE, lw=0.7)
    if data is not None:
        ax.plot(np.asarray(data)[:, 0], np.asarray(data)[:, 1], ".", color=PALETTE[1], ms=1.5, alpha=0.4)
    ax.plot(N[:, 0], N[:, 1], "o", color=PANNON_BLUE, ms=3.5)
    if steady_state is not None:
        ax.plot(*steady_state, color="black", lw=1.8, label="steady state")
        ax.legend(fontsize=8, frameon=False)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return ax
