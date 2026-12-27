#!/bin/bash
# run_all.sh <folder with cp2k.psmp> <tag> <run folder> ... : runs run.inp of every folder with 2 MPI ranks x 1 thread, output in <run folder>/<tag>/run.out
# set CP2K_DATA_DIR to the data folder of the CP2K source tree before
R=$(realpath "$1"); T=$2; shift 2; export OMP_NUM_THREADS=1
for d in "$@"; do (mkdir -p "$d/$T"; cd "$d/$T"; for f in ../*.in[pc]; do ln -sf "$f" .; done; mpirun -n 2 "$R/cp2k.psmp" -i run.inp -o run.out > run.err 2>&1; echo "$d exit $?"); done
