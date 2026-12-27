#!/usr/bin/env python3
"""STM image of h-BN 2 Angstrom above the layer (empty states up to 4 eV above the Fermi energy) with GPW and GAPW.
usage: plot_hBN.py <runs folder> <tag> <output.png>"""
import os, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compare_images.py")).read(); exec(src[src.index("import sys"):src.index("runs, tag")])
r, tag, out = sys.argv[1:4]
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"], "font.size": 9})
P = {}
for m in ("GPW", "GAPW"):
    a, h, at = cube(f"{r}/4_hBN/{m}/{tag}/run-STM_00_00003-1_0.cube"); i = int(round((at[:, 4].max() + 2.0 / A) / h[2, 2])); P[m] = a[:, :, i]
fig, ax = plt.subplots(1, 3, figsize=(7.0, 2.35), gridspec_kw=dict(width_ratios=[1, 1, 1.15]), constrained_layout=True)
n = P["GPW"].shape; L = 6
for k, (m, lab) in enumerate((("GPW", "(a) GPW"), ("GAPW", "(b) GAPW (new)"))):
    q = np.block([[P[m]] * 2] * 2); I, J = np.indices((2 * n[0] + 1, 2 * n[1] + 1)); x = (I * h[0, 0] + J * h[1, 0]) * A; y = (I * h[0, 1] + J * h[1, 1]) * A
    im = ax[k].pcolormesh(x, y, q * 1e4, cmap="inferno", vmin=0, vmax=np.ceil(P["GPW"].max() * 1e4 / 5) * 5, rasterized=True)
    ax[k].set(xlim=(0, L), ylim=(2, 2 + L), aspect="equal", xlabel="$x$ (Å)", ylabel="$y$ (Å)", title=lab); ax[k].set_xticks(range(0, L + 1, 2)); ax[k].set_yticks(range(2, 3 + L, 2))
c = fig.colorbar(im, ax=ax[1], label="tunnelling density (10$^{-4}$ bohr$^{-3}$)"); c.set_ticks(range(0, int(c.vmax) + 1, 5))
ys = np.arange(n[1]) * h[1, 1] * A; row = np.where((ys > 3) & (ys < 7), P["GPW"].max(axis=0), 0).argmax(); xl = (np.arange(-n[0], 2 * n[0]) * h[0, 0] + row * h[1, 0]) * A   # grid line through the maxima of the image
yl = ys[row]
for k in (0, 1): ax[k].axhline(yl, color="white", ls=":", lw=1)
for m, s in (("GPW", dict(color="black", lw=2.5)), ("GAPW", dict(color="tab:orange", ls="--", lw=1.5))): ax[2].plot(xl, np.tile(P[m][:, row], 3) * 1e4, label=m, **s)
ax[2].grid(True, color="0.85", linewidth=0.5); ax[2].set_axisbelow(True)
ax[2].set(xlabel="$x$ (Å)", ylabel="tunnelling density\n(10$^{-4}$ bohr$^{-3}$)", title="(c) along the dotted line", xlim=(0, L), ylim=(0, 30)); ax[2].set_xticks(range(0, L + 1, 2)); ax[2].set_yticks(range(0, 31, 10))
print("dotted line at y =", yl, "Angstrom")
ax[2].legend(loc="upper right", ncol=2, handlelength=1.5, columnspacing=1.0, frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
fig.savefig(out, dpi=250); print("largest relative difference (%)", 100 * abs(P["GPW"] - P["GAPW"]).max() / P["GPW"].max())
