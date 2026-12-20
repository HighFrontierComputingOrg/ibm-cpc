# 1960s computing studies: SOR and UTOPIA

The repository's main focus is the IBM CPC: its historical environment and
the ADI and Simplex problems proposed for it. This folder keeps two separate
numerical-computing studies together under the repository's 1960s and CDC
6600-oriented track. Neither is part of the CPC simulator.

These are modern Python examples and historical notes, not CDC 6600 emulators.
The CDC 6600 is the organizing context for this project grouping; it should
not be read as a claim that every cited calculation originally ran on that
machine.

## SOR

[Successive over-relaxation](sor/readme.md) demonstrates an iterative solution
to a small grid equation. Its source notes cover David Young and Charles
Warlick's 1955 ORDVAC paper and the 1967 Forsythe-Moler text. It is grouped
with the 1960s computing studies but is not one of the proposed CPC workloads.

Run the example from the repository root:

```sh
.venv/bin/python docs/sor/sor.py
```

## UTOPIA

[The UTOPIA notes](utopia/readme.md) cover satellite range-rate tracking,
navigation, and geodesy around Sputnik and Transit. The guide identifies
UNIVAC and IBM 7094 work in its historical account; the included Python
examples use synthetic data and do not reproduce the original calculations.

Run either example from the repository root:

```sh
.venv/bin/python docs/utopia/sputnik1.py
.venv/bin/python docs/utopia/sputnik2.py
```
