#!/usr/bin/env python3
"""STM images 2 Angstrom above the He atom of the report and above h-BN with GPW and GAPW, from the cube files in runs/."""
import gzip
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ANGSTROM = 0.529177210903  # Angstrom per bohr
HEIGHT = 2.0  # Angstrom above the highest atom
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial"], "font.size": 9,
                     "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans"})


def read_cube(name):
    with gzip.open(f"{HERE}/runs/{name}", "rt") as f:
        f.readline()
        f.readline()
        n_atoms = abs(int(f.readline().split()[0]))
        axes = [f.readline().split() for _ in range(3)]
        atoms = np.array([[float(x) for x in f.readline().split()] for _ in range(n_atoms)])
        shape = [int(a[0]) for a in axes]
        return np.array(f.read().split(), float).reshape(shape), np.array([[float(x) for x in a[1:]] for a in axes]), atoms


def row(axes, files, scale, unit, vmax, vstep, xlim, ylim, name, repeat):
    planes = {}
    for method, cube in files.items():
        data, h, atoms = read_cube(cube)
        planes[method] = data[:, :, int(round((atoms[:, 4].max() + HEIGHT / ANGSTROM) / h[2, 2]))] * scale
    n = planes["GPW"].shape
    i, j = np.indices(((repeat + 1) * n[0] + 1, (repeat + 1) * n[1] + 1)) - 0.5  # corners of the pixels
    x, y = (i * h[0, 0] + j * h[1, 0]) * ANGSTROM, (i * h[0, 1] + j * h[1, 1]) * ANGSTROM
    y_grid = np.arange(n[1]) * h[1, 1] * ANGSTROM
    line = np.where((y_grid > ylim[0] + 1) & (y_grid < ylim[1] - 1), planes["GPW"].max(axis=0), 0).argmax()
    for ax, method in zip(axes, ("GPW", "GAPW")):
        im = ax.pcolormesh(x, y, np.tile(planes[method], (repeat + 1, repeat + 1)), cmap="inferno", vmin=0, vmax=vmax, rasterized=True)
        ax.axhline(y_grid[line], color="white", ls=":", lw=1)
        ax.set(xlim=xlim, ylim=ylim, aspect="equal", xlabel="$x$ (Å)", ylabel="$y$ (Å)", title=f"{name}, {method}")
        ax.xaxis.set_major_locator(plt.MultipleLocator(2))
        ax.yaxis.set_major_locator(plt.MultipleLocator(2))
    plt.colorbar(im, ax=axes[1], ticks=np.arange(0, vmax + 1, vstep), label=f"tunnelling density\n({unit})")
    x_line = (np.arange(-n[0], 2 * n[0]) * h[0, 0] + line * h[1, 0]) * ANGSTROM
    axes[2].plot(x_line, np.tile(planes["GPW"][:, line], 3), color="black", lw=2.5, label="GPW")
    axes[2].plot(x_line, np.tile(planes["GAPW"][:, line], 3), color="tab:orange", lw=1.5, ls="--", label="GAPW")
    axes[2].set(xlim=xlim, ylim=(0, 1.5 * vmax), xlabel="$x$ (Å)", ylabel=f"tunnelling density\n({unit})", title="along the dotted line")
    axes[2].xaxis.set_major_locator(plt.MultipleLocator(2))
    axes[2].yaxis.set_major_locator(plt.MultipleLocator(2 * vstep))
    axes[2].grid(True, color="0.85", linewidth=0.5)
    axes[2].set_axisbelow(True)
    axes[2].legend(loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
    print(name, "largest difference (% of the largest GPW value):", 100 * abs(planes["GPW"] - planes["GAPW"]).max() / planes["GPW"].max(),
          "largest value", planes["GPW"].max())


fig, ax = plt.subplots(2, 3, figsize=(7.4, 4.8), gridspec_kw={"width_ratios": [1, 1, 1.15]}, constrained_layout=True)
he = "STM_GAPW-STM_00_00006-1_0.cube.gz"
bn = "run-STM_00_00003-1_0.cube.gz"
row(ax[0], {m: f"1_user_He/{m}/after/{he}" for m in ("GPW", "GAPW")}, 1e5, "10$^{-5}$ bohr$^{-3}$", 40, 10, (0, 8), (0, 8), "He atom", 1)
row(ax[1], {m: f"4_hBN/{m}/after/{bn}" for m in ("GPW", "GAPW")}, 1e4, "10$^{-4}$ bohr$^{-3}$", 20, 5, (0, 6), (2, 8), "h-BN", 2)
for a, label in zip(ax.flat, "abcdef"):
    a.text(0.03, 0.97, f"({label})", transform=a.transAxes, va="top", ha="left", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
fig.savefig(f"{HERE}/He_and_hBN_stm_gpw_gapw.png", dpi=200)
