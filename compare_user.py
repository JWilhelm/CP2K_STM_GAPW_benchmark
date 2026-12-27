#!/usr/bin/env python3
"""helium atom of the user: images of GAPW and GPW, by distance from the atom. usage: compare_user.py <runs folder> <tag>"""
import sys, glob, os, importlib.util, numpy as np
sys.dont_write_bytecode = True
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compare_images.py")).read(); exec(src[src.index("import sys"):src.index("runs, tag")])
r, tag = sys.argv[1:3]
for f in sorted(glob.glob(f"{r}/1_user_He/GPW/{tag}/*.cube")):
    a, h, at = cube(f); b, _, _ = cube(f.replace("/GPW/", "/GAPW/")); i = np.indices(a.shape).reshape(3, -1).T @ h
    d = np.linalg.norm(i - at[0, 2:5], axis=1).reshape(a.shape) * A; dv = abs(np.linalg.det(h))
    print(os.path.basename(f), f"integral GPW {a.sum()*dv:.4f} GAPW {b.sum()*dv:.4f}", *(f"| {lo}-{hi} A: max {abs(a[m]).max():.2e} largest diff {abs(a-b)[m].max():.1e}" for lo, hi in ((0, 1), (1, 2), (2, 4)) for m in [(d >= lo) & (d < hi)]))
