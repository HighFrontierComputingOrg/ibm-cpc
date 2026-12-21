# IBM CPC

This repository explores the numerical methods and computing history around
the IBM Card-Programmed Electronic Calculator. Its examples are small
enough to inspect and run, but illustrate important ideas in linear algebra:
optimizing a constrained plan, solving a grid equation iteratively, and
seeing how finite-precision arithmetic affects a calculation.

The CPC's absence from most retrocomputing environments is surprising given
its influence. IBM shipped more than 5,000 604 units, while the CPC connected
the 604 with a 402/407 accounting machine, 521/527 punch, and relay memory
boxes. The resulting hybrid was important for computational modeling
and simulation before the IBM 650 and 701 arrived.

Several features make this different from typical stored-program machine
preservation:

- **Plugboard configuration.** A 604 program is a physical net of jumper wires
  across 60 control-panel steps. CPC configurations extend across multiple
  synchronized panels and interconnected machines, including wiring for
  column splits, X-punch signs, and digit selectors. A usable environment
  therefore needs a clear declarative representation or interface for
  plugboard netlists, not just arithmetic and machine-state behavior.
- **No standardized software archive.** 604 and CPC setups were often
  site-specific unit-record decks tied to custom wiring. Famous floating-point
  decks from Northrop, Douglas Aircraft, Los Alamos, RAND, and elsewhere depended
  on local panel configurations rather than a shared instruction set or
  operating system.
- **Hybrid, timed behavior.** Card feed, punching, checking, and 604
  calculation interact across electromechanical timing. A faithful
  environment must model card-cycle synchronization, BCD calculation,
  asynchronous parallel operation, relays, interlocks, half-adjustment, and
  program-step suppression.
- **A niche between eras.** The plugboard-plus-electronic-calculator era
  occupies the transition between mechanical calculators and stored-program
  mainframes. It has attracted fewer preservation enthusiasts than either
  group, despite a brief but consequential existence in the late 1940s and
  early 1950s.

The repository's main focus is the IBM CPC and the ADI and Simplex problems
that motivate its proposed linear-algebra simulator. SOR and UTOPIA are
separate historical-computing studies, grouped under `docs/` as part of the
1960s/CDC 6600 track; they are not CPC workloads. Historical papers, manuals,
transcriptions, and scans are kept alongside the code so the examples can be
compared with their sources. For background on the machine, see the
[Columbia IBM CPC history page](https://www.columbia.edu/cu/computinghistory/cpc.html).

## Project structure

- `cpc/`, `adi/`, and `simplex/` contain the primary CPC-related environment
  work and its ADI and Simplex examples.
- `docs/sor/` and `docs/utopia/` contain separate 1960s/CDC 6600-oriented
  studies. They are not CPC workloads; see the [docs index](docs/readme.md).

## CPC projects

### Simplex: planning under constraints

The [refinery example](simplex/simplex.py) turns a running-plan problem into
linear programming: choose how much of each crude-oil operation to run while
respecting crude supplies and product limits, and maximize profit. Product
limits are ceilings, so the best plan may leave some demand unmet if making
more would not be profitable.

Run the Python model from the repository root:

```sh
.venv/bin/python -m simplex.simplex
```

Six [Octave PFI examples](simplex/pfi-octave/) build the Simplex algorithm
in stages—from updating a full tableau to revised-simplex techniques such as
pricing, FTRAN, BTRAN, and the ratio test. Run the first stage with
`octave simplex/pfi-octave/smpl1.m`; replace `smpl1.m` with `smpl2.m` through
`smpl6.m` to explore the rest. The corresponding [Python PFI ports](simplex/pfi-python/)
cover the same example. The [Simplex guide](simplex/readme.md) and
[PFI source notes](simplex/pfi-octave/readme.md) provide more detail.
The model comes from the refinery-planning work documented in
[Symonds's Chapter 3 notes](simplex/1955-symonds-chp3.md).

The CPC proposal targets a PFI version of the Symonds refinery problem. The
existing staged PFI examples still use a separate widget-production model;
they are algorithm references, not the refinery workload. See the
[CPC linear-algebra proposal](cpc/cpc-linear-algebra-proposal.md).

### ADI: solving a grid equation for the CPC

The [ADI example](adi/adi.py) solves a small discrete Laplace problem by
alternating row and column sweeps. The CPC linear-algebra proposal targets the
separate, reconstructed nine-by-nine corner-flow heat problem related to
reservoir modeling. These are upstream-oriented examples; the reconstruction
is not a complete oil-reservoir simulator.

Run the small ADI example from the repository root:

```sh
.venv/bin/python -m adi.adi
```

The [ADI guide](adi/readme.md) describes both examples and links the
corner-flow reconstruction to Peaceman's
[1990 retrospective](adi/1990-peaceman.pdf). Its
[elliptical reservoir investigation](adi/elliptical_reservoir_investigation.md)
covers the proposed later Figure 8 quarter-domain workload.

### CPC environment proof of concept

The [CPC folder](cpc/) contains historical machine manuals and a
[proof-of-concept design](cpc/cpc-environment-poc.md) for a small behavioral
model. The proposal focuses on the CPC's card-driven workflow, decimal
arithmetic, control panel, and storage. It is not implemented, and does not
aim to reproduce the complete machine or its timing.

### CPC numerical examples

The [numerical examples guide](cpc/msc/readme.md) covers repeated complex
squaring and matrix inversion with iterative improvement. These are small
arithmetic demonstrations associated with the CPC work, not the ADI or PFI
problem workloads.

## Other historical-computing studies

The projects below are organized under `docs/` as a separate 1960s/CDC 6600
track. They are independent numerical and historical studies, not part of the
CPC simulator's scope.

### SOR: successive over-relaxation

[SOR](docs/sor/sor.py) is an iterative method for a small grid equation. It
shares a teaching problem with the ADI example, making their different
solution paths easy to compare, but SOR is not one of the proposed CPC
workloads. Its historical sources include Young and Warlick's 1955 ORDVAC
paper and the 1967 Forsythe-Moler text; the folder is grouped with the
repository's CDC 6600-era studies, not presented as a CPC program.

Run it from the repository root:

```sh
.venv/bin/python docs/sor/sor.py
```

See the [SOR guide](docs/sor/readme.md) for the numerical example and source
notes.

### UTOPIA: satellite tracking, navigation, and geodesy

The [UTOPIA examples](docs/utopia/) explore satellite range-rate tracking
around Sputnik and Transit. They belong to the separate 1960s/CDC 6600
historical-computing track, not to the CPC work. The examples use modern
Python and synthetic data; they are not CDC 6600 emulations or
reconstructions of recorded Sputnik data. The historical notes identify
UNIVAC and IBM 7094 work, so the CDC 6600 is the organizing context for this
project grouping, not a claim that those source calculations ran on that
machine.

Run either example from the repository root:

```sh
.venv/bin/python docs/utopia/sputnik1.py
.venv/bin/python docs/utopia/sputnik2.py
```

The [UTOPIA guide](docs/utopia/readme.md) covers the equations, historical
background, limitations, and sources.
