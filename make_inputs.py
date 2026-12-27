#!/usr/bin/env python3
"""STM images with GAPW and GPW. usage: make_inputs.py <test.inp of the user> <output folder>
bias -60 V contains every occupied state: this image must be equal to the electron density of the same run
(GAPW: to the density of the soft basis functions, DENSITY_INCLUDE SOFT_DENSITY)."""
import os, sys, re
user, out = open(sys.argv[1]).read(), sys.argv[2]
for m in ("GAPW", "GPW"):                                     # 1. the input as uploaded, and the same with GPW
    d = f"{out}/1_user_He/{m}"; os.makedirs(d, exist_ok=True)
    open(f"{d}/run.inp", "w").write(re.sub(r"METHOD GAPW", f"METHOD {m}", user))
def run(name, tag, method, cell, xyz, basis, pot, q, bias, cutoff=400):
    d = f"{out}/{name}/{tag}"; os.makedirs(d, exist_ok=True)
    kinds = "".join(f"    &KIND {e}\n      BASIS_SET {basis[e]}\n      POTENTIAL {pot[e]}\n    &END KIND\n" for e in basis)
    dens = "SOFT_DENSITY" if method == "GAPW" else "TOTAL_HARD_APPROX"
    open(f"{d}/run.inp", "w").write(f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT run
  RUN_TYPE ENERGY
&END GLOBAL
&FORCE_EVAL
  METHOD QUICKSTEP
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    BASIS_SET_FILE_NAME EMSL_BASIS_SETS
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    POTENTIAL_FILE_NAME ALL_POTENTIALS
    &MGRID
      CUTOFF {cutoff}
      REL_CUTOFF 50
    &END MGRID
    &PRINT
      &E_DENSITY_CUBE
        DENSITY_INCLUDE {dens}
        STRIDE 1
      &END E_DENSITY_CUBE
      &STM
        BIAS [eV] {bias}
        STRIDE 1
        TH_TORB S
        TH_TORB PZ
        TH_TORB DZ2
      &END STM
    &END PRINT
    &QS
      EPS_DEFAULT 1.0E-12
      METHOD {method}
    &END QS
    &SCF
      ADDED_MOS 20
      EPS_SCF 1.0E-7
      MAX_SCF {400 if tag == "GAPW_all_electron" else 100}
      SCF_GUESS ATOMIC
      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD BROYDEN_MIXING
      &END MIXING
      &SMEAR
        ELECTRONIC_TEMPERATURE 300
        METHOD FERMI_DIRAC
      &END SMEAR
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &SUBSYS
    &CELL
{cell}
    &END CELL
    &COORD
{xyz}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
""")
def hexcell(a, n, c): return f"      ABC {a * n} {a * n} {c}\n      ALPHA_BETA_GAMMA 90 90 120"
def layer(a, n, atoms):
    r = ""
    for e, u, v, z in atoms:
        for i in range(n):
            for j in range(n):
                r += f"      {e} {a * ((i + u) - 0.5 * (j + v)):.6f} {a * 3 ** 0.5 / 2 * (j + v):.6f} {z:.4f}\n"
    return r
g = dict(C="GTH-PBE-q4", Mo="GTH-PBE-q14", S="GTH-PBE-q6", B="GTH-PBE-q3", N="GTH-PBE-q5")
b = "DZVP-MOLOPT-SR-GTH"
gr = layer(2.46, 3, [("C", 1 / 3, 2 / 3, 5.0), ("C", 2 / 3, 1 / 3, 5.0)])
ms = layer(3.16, 3, [("Mo", 1 / 3, 2 / 3, 5.0), ("S", 2 / 3, 1 / 3, 5.0 + 1.565), ("S", 2 / 3, 1 / 3, 5.0 - 1.565)])
bn = layer(2.504, 4, [("B", 1 / 3, 2 / 3, 5.0), ("N", 2 / 3, 1 / 3, 5.0)])
for m in ("GAPW", "GPW"):
    run("2_graphene", m, m, hexcell(2.46, 3, 15.0), gr, dict(C=b), g, 0, "-60.0 -1.0 1.0")
    run("3_MoS2", m, m, hexcell(3.16, 3, 16.0), ms, dict(Mo=b, S=b), g, 0, "-200.0 -1.0 3.0")   # the 4s states of Mo are 62 eV below the Fermi energy
    run("4_hBN", m, m, hexcell(2.504, 4, 15.0), bn, dict(B=b, N=b), g, 0, "-200.0 -6.0 4.0")
run("2_graphene", "GAPW_all_electron", "GAPW", hexcell(2.46, 3, 15.0), gr, dict(C="6-31G*"), dict(C="ALL"), 0, "-400.0 -1.0 1.0")
run("4_hBN", "GAPW_all_electron", "GAPW", hexcell(2.504, 4, 15.0), bn, dict(B="6-31G*", N="6-31G*"), dict(B="ALL", N="ALL"), 0, "-600.0 -6.0 4.0")
# 5. graphene again, reference energy 0.6 eV above the Fermi energy, so that all four half-filled states at the Dirac point are below it
for m in ("GAPW", "GPW"):
    d = f"{out}/5_graphene_ref_energy/{m}"; os.makedirs(d, exist_ok=True)
    t = open(f"{out}/2_graphene/{m}/run.inp").read().replace("BIAS [eV] -60.0 -1.0 1.0", "BIAS [eV] -60.0 -1.6\n        REF_ENERGY [eV] -1.5")
    open(f"{d}/run.inp", "w").write(t)
