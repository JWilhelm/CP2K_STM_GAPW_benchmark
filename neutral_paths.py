#!/usr/bin/env python3
"""Replaces account name, host name and cluster paths in all text files of this folder by neutral words (CP2K prints them in its outputs).
usage: neutral_paths.py <folder> <account name> <pattern of the host names> <name of the working folder>"""
import gzip, os, re, sys
folder, account, host, work = sys.argv[1:5]
def neutral(t):
    out, skip = [], False
    for l in t.split("\n"):
        if skip and (re.fullmatch(r"\s{20,}\S.*", l) or re.fullmatch(r" [A-Z0-9]+\|\s{10,}\S.*", l)): continue   # second part of a path broken into lines
        skip = False
        if re.search(r"/scratch/|/pc2/|/tmp/" + account, l):
            skip = bool(re.search(r"PROGRAM S\w+ IN |^ [A-Z0-9]+\| ", l))
            l = re.sub(r"(/scratch/|/pc2/|/tmp/" + account + r")[^\s\"':,)]*", "/path/to/folder", l)
        out.append(re.sub(host, "node", l.replace(account, "user")))
    return "\n".join(out)
for d, _, fs in os.walk(folder):
    if ".git" in d.split(os.sep): continue
    for f in fs:
        p = os.path.join(d, f)
        if f.endswith((".png", ".cube.gz", "neutral_paths.py")) or os.path.islink(p): continue
        op = gzip.open if f.endswith(".gz") else open
        with op(p, "rt", errors="replace") as h: t = h.read()
        n = neutral(t)
        if n != t:
            with op(p, "wt") as h: h.write(n)
        if re.search(account + "|" + work + "|" + host, n): print("still in", p)
