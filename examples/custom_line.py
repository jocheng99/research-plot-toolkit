"""Minimal example; replace synthetic arrays with your own measurements."""

import matplotlib.pyplot as plt
import numpy as np

from research_plot_toolkit import figure_size, publication_style, save_figure

x = np.linspace(0, 5, 100)
with publication_style(font_size=9):
    fig, ax = plt.subplots(figsize=figure_size(89, 65), layout="constrained")
    ax.plot(x, np.exp(-x), label="Exponential", linestyle="-")
    ax.plot(x, 1 / (1 + x), label="Reciprocal", linestyle="--")
    ax.set(xlabel="x (a.u.)", ylabel="Response (a.u.)", title="Synthetic functions")
    ax.legend()
    save_figure(fig, "outputs/custom_line")
    plt.close(fig)
