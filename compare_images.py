#!/usr/bin/env python3
"""(1) image that contains all occupied states against the electron density of the same run; (2) images of GAPW against GPW at several heights.
usage: compare_images.py <runs folder> <tag>"""
import sys, glob, os, numpy as np
A = 0.529177210903
def cube(fn):
    with open(fn) as f:
        f.readline(); title = f.readline(); n = abs(int(f.readline().split()[0]))
        ax = [f.readline().split() for _ in range(3)]; at = [list(map(float, f.readline().split())) for _ in range(n)]
        N = [int(a[0]) for a in ax]; h = np.array([[float(x) for x in a[1:]] for a in ax])
        return np.array(f.read().split(), float).reshape(N), h, np.array(at)
runs, tag = sys.argv[1:3]
def images(d):
    r = {}
    for f in sorted(glob.glob(f"{d}/{tag}/*STM*.cube")):
        p = os.path.basename(f).split("STM_")[-1].split("-")[0].split("_"); r[(int(p[-2]), int(p[-1]))] = f
    return r
for d in sorted(glob.glob(f"{runs}/[2345]*/*")):
    im = images(d); dens = [f for f in glob.glob(f"{d}/{tag}/*DENSITY*.cube") if "STM" not in f]
    if (0, 1) not in im or not dens: print(d, "no images"); continue
    a, h, _ = cube(im[(0, 1)]); b, _, _ = cube(dens[0]); dv = abs(np.linalg.det(h))
    print(f"{d}: image at the most negative bias: {a.sum() * dv:.6f} electrons, density cube {b.sum() * dv:.6f}; largest difference {abs(a - b).max():.2e}, largest value {abs(b).max():.4f} (1/bohr^3)")
names = {0: "s", 3: "pz", 9: "dz2"}
print("\n| system | tip orbital | bias | height above the top atom (Å) | largest value GPW (atomic units: s tip 1/bohr³, pz 1/bohr⁵, dz2 1/bohr⁷) | largest difference GAPW - GPW (% of it) | correlation |\n|---|---|---|---|---|---|---|")
for s in sorted(glob.glob(f"{runs}/[2345]*")):
    g = images(s + "/GPW")
    for other in ("GAPW", "GAPW_all_electron"):
        o = images(f"{s}/{other}")
        for k in sorted(set(g) & set(o)):
            a, h, at = cube(g[k]); b, hb, _ = cube(o[k])
            if a.shape != b.shape: print("| ", s, other, "grids differ |"); continue
            for z in (1.0, 2.0, 3.0, 4.0):
                i = int(round((at[:, 4].max() + z / A) / h[2, 2])); p, q = a[:, :, i], b[:, :, i]
                if abs(p).max() == 0: continue
                print(f"| {os.path.basename(s)} {other} | {names.get(k[0], k[0])} | {k[1]} | {z:.0f} | {abs(p).max():.3e} | {100 * abs(p - q).max() / abs(p).max():.2f} | {np.corrcoef(p.ravel(), q.ravel())[0, 1]:.5f} |")
