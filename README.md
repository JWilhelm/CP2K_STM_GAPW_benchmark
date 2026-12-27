# CP2K STM images with GAPW

Benchmark for the CP2K pull request that lets `DFT%PRINT%STM` work with `METHOD GAPW` (`src/stm_images.F`, `change.patch`). The crash was reported in the CP2K mailing list, with the solution that is used now: https://lists.cp2k.org/archives/cp2k-user/2016-July/007885.html

GAPW splits the density into a soft part on the grid and corrections inside small spheres around the atoms. Outside the spheres, where the tip is, the soft part is very close to the full density. The image is therefore computed from the soft part.

![STM image of h-BN with GPW and with GAPW](hBN_stm_gpw_gapw.png)

Image of the empty states up to 4 eV above the Fermi energy, 2 Å above an h-BN layer (`plot_hBN.py`).

![STM images 2 Å above the He atom of the report and above h-BN](He_and_hBN_stm_gpw_gapw.png)

The same for the He atom of the report (first image file of the run) and h-BN, 2 Å above the atoms (`plot_He_and_hBN.py`).

## Test set (`runs`)

1. He atom, the input of the report (GAPW, and the same input with GPW)
2. graphene, 18 atoms; 3. MoS₂, 27 atoms; 4. h-BN, 32 atoms (periodic in x and y), PBE, DZVP-MOLOPT-SR-GTH, GPW and GAPW; graphene and h-BN also with all electrons (6-31G*)
5. graphene with the reference energy 0.6 eV above the Fermi energy

`before` = current CP2K master: every GAPW run that reached the image stopped with "CPASSERT failed" (runs 1 to 4; the all-electron graphene run did not converge with the smaller `MAX_SCF` used then, so it never reached the image); `after` = with the change.

## Result

- [table_all_images.md](table_all_images.md), first part: an image that contains all occupied states must be equal to the soft electron density of the same run. It is, within 1E-7 bohr⁻³, for h-BN and graphene 5. In graphene 2 it is not, with GPW and GAPW alike: at the Dirac point four half-filled states lie at the Fermi energy, and only the two that are numerically below it enter the image. With the higher reference energy (5) all four are below it.
- Second part: GAPW against GPW 1 to 4 Å above the layer for three tip orbitals. For h-BN and graphene 5 the largest difference in a plane is at most 0.03 % of the largest GPW value of this plane, if that value is above 2E-7 (atomic units of the table). MoS₂ is no test of the image: with these pseudopotentials GAPW treats the atoms without corrections inside spheres, so both methods give identical numbers. It only shows that the run no longer stops. In graphene 2 the difference is 2 to 5 % for the small bias voltages (-1 and 1 V), for the reason given above. The column "bias" of the table is the position in the `BIAS` list of the input (h-BN: -200, -6, 4 V; graphene 2: -60, -1, 1 V; graphene 5: -60, -1.6 V).
- The all-electron images of h-BN and graphene differ strongly from the GTH images far from the layer; they use a different basis set, so this comparison says nothing about the change. For h-BN the image of all occupied states agrees with the soft density of its own run within 1E-7 bohr⁻³.
- Run time of the nine h-BN images (`th_stm_image` in the outputs, 2 MPI ranks): 33.7 s with GAPW, 32.5 s with GPW.
- [table_user_helium.md](table_user_helium.md): He atom; outside of 1 Å from the atom the images agree with GPW within 4E-7 bohr⁻³, inside they differ, as they must for the soft part.
- In h-BN only N has corrections inside a sphere; B is treated as in GPW. With all electrons both elements have them.

The image files (cube) of the He atom and the two of h-BN in the figure are in `runs/1_user_He/*/after` and `runs/4_hBN/*/after`; the others are left out.

## Run it again

The input of the report is `input_of_the_report/test.inp` (posted by Matt W in the CP2K mailing list, link above).

    python3 make_inputs.py input_of_the_report/test.inp runs
    export CP2K_DATA_DIR=<CP2K source tree>/data
    ./run_all.sh <folder with cp2k.psmp> after runs/*/*
    python3 compare_images.py runs after; python3 compare_user.py runs after
    gunzip -k runs/4_hBN/*/after/*.cube.gz; python3 plot_hBN.py runs after hBN_stm_gpw_gapw.png

`before`: CP2K master of 27 December 2026, commit bd889df7c8; `after`: the same source with the change. The runs were made with the first version of the change; afterwards only a comment and a sentence of the input description were added. The regtests ran with the final version. GCC 14.3, AMD EPYC (Zen 3), 2 MPI ranks, 1 thread. Account name, host names and cluster paths in the outputs were replaced with `neutral_paths.py`.

Inputs that stopped with an input error or did not converge in a first attempt were corrected and run again; the outputs show the last attempt.

Run time of the CP2K regtests (slowest of ten runs, 2 MPI ranks x 2 threads, wall time of the whole command): `H2O-gapw-stm.inp` 0.8 s.
