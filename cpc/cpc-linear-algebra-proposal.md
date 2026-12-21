# CPC Linear-Algebra Simulator: Proposal

## Purpose

This proposal narrows the first CPC linear-algebra simulator to two concrete,
small teaching problems:

- A PFI version of Symonds's maximum-profit refinery running-plan problem,
  guided by the existing staged PFI examples.
- The reconstructed CPC heat-flow-around-a-corner ADI example shown in
  Figure 6 of Peaceman's 1990 retrospective.

The existing [one-card multiplication demo](demo.py) should remain the
introductory example. Use the Feynman algebra problem as a core iterative
arithmetic smoke test before running the two main workloads. PFI and ADI would
be separate programs running on a shared CPC execution and card-handling
model, not general-purpose PFI and reservoir simulators. The Symonds refinery
data are a book example, not a claim to reproduce RAND's original cards or
program. The ADI example reconstructs the CPC problem's geometry and boundary
conditions; its chosen initial state and iteration parameter are not presented
as original inputs.
This proposal concerns the CPC configuration described by the 412/418, 605,
527, and 941 references—not the separate Type 604 and 521 machine in
[`605-vs-604.md`](605-vs-604.md).
The accompanying [user-experience investigation](cpc-linear-algebra-ux-investigation.md)
considers how to make the two workloads approachable as learning experiences.

## Scope change

The current POC describes a behavioral teaching model: it uses abstract card
records, models selected machine cycles and panel actions, and defers a
physical card layout and detailed electromechanical behavior. The proposed
extension would add explicit resource limits, sequential decks, sorting and
reversal, and operator-controlled pass boundaries. That is a substantial
scope increase, so it should be introduced in layers rather than folded into
the current multiply demo.

The two workloads also tell a coherent oil-industry story: the ADI example
represents an upstream reservoir-related heat-flow calculation, while the
PFI example would apply linear programming to downstream refinery planning.
They are separate problems, not a coupled simulation.

| POC area | Proposed effect |
|---|---|
| Machine configuration | Keep installation profiles distinct, but model only the profile details needed by these two examples first. |
| Working storage | Model addressed devices and their capacities, not a single unlimited host-language matrix or a flat pool of interchangeable words. |
| Card I/O | Promote cards, decks, stackers, readers, and sort/reverse/reload operations to explicit machine objects. |
| Program control | Restrict workload behavior to configured panel actions and observable selector/branch signals. |
| Algorithms | Implement PFI for the Symonds refinery running plan and the reconstructed corner-flow ADI problem; defer general-purpose solvers. |
| Operations | Add card/pass counts and explicit operator steps first; make timing and mechanical faults optional, profile-driven layers. |

## Initial reference problems

| Workload | Reference problem | Scale and known behavior |
|---|---|---|
| PFI simplex | [Symonds refinery model](../simplex/readme.md#simplex-and-refinery-modeling) and [tableau implementation](../simplex/simplex.py) | Five refinery operations, four crude-supply constraints, and four product limits. The existing tableau solver reports about $67,833 weekly profit; the PFI formulation is to be derived and compared against it. |
| ADI heat flow | [Corner-flow reconstruction](../adi/corner_flow_reconstruction.py), [ADI notes](../adi/readme.md#reconstructed-cpc-corner-flow-problem), and [elliptical reservoir investigation](../adi/elliptical_reservoir_investigation.md) | The first target is a 9×9 lattice with 45 active points and an eight-point maximum line. Figure 8 of the retrospective describes a later elliptical quarter-domain reservoir problem. |

The ADI geometry and boundary types come from Figure 6 on page 116 of
[Peaceman's 1990 retrospective](../adi/1990-peaceman.pdf#page=11), which
describes the CPC calculation. The Python reconstruction supplies its own
initial guess and ADI parameter, so it is a structural and numerical
reference—not a transcription of the original printed run.

## Core smoke test: Feynman's algebra problem

Use the existing [Feynman algebra problem](msc/algebra.py) as a core smoke
test for the simulator's arithmetic and repeated-operation path. It starts
with a complex value and repeatedly squares it using
\((x+iy)^2 = (x^2-y^2) + i(2xy)\), printing each intermediate pair. Compare
the simulator's ordered results with the script's output at the selected
numeric precision. This is a compact execution check, not a third main
workload or a requirement to support general complex arithmetic.

## Proposed architecture

```text
       9x9 corner-flow ADI workload          PFI workload
           row/column sweeps          refinery operation planning
                    \                              /
                     +---- CPC program signals ---+
                                  |
       +---------------- CPC machine profile ----------------+
       | 412/418 card reader | 605 calculator | 941 storage |
       |        527 punch/stacker | panel wiring              |
       +------------------------------------------------------+
                                  |
       input deck -> reader -> working storage -> punch stacker
                                  |
                        operator / sorter / reload
```

Possible core concepts:

- **Machine profile:** component types, word capacities, card rate, numeric
  representation, and available control-panel actions for one installation.
- **Working-storage map:** individually addressed counter and 941 locations,
  with transfers constrained by the modeled channels and panel configuration.
- **Card record and deck:** immutable card data plus an ordered deck that is
  consumed sequentially. The workload cannot index the source deck or keep a
  full matrix in host memory.
- **Reader, punch stacker, and sorter:** each read, punch, sort, reversal, and
  reload is an explicit event with card counts and resulting deck order.
- **Operator state:** a run can pause between passes until the operator
  acknowledges a printed check, turns/reloads a deck, or supplies sorted
  output to the next pass.
- **Numeric profile:** signed decimal values with a declared precision and
  rounding or truncation after each modeled operation. Floating-point-style
  wiring, if included, belongs to a specific profile rather than being an
  implicit Python `float`.
- **Workload program:** a panel-oriented sequence of operations and permitted
  branches, separate from the machine state and the card data.

The simulator implementation may use ordinary Python iteration to feed cards
through a device. The constraint is that an algorithm workload must not
silently bypass the device model by looping over an in-memory 2D array. The
Python ADI reconstruction and tableau-based Symonds solver remain
unconstrained numerical references; the existing staged widget-PFI code is an
algorithm reference, not the refinery model. The simulated workloads must
read and write through their modeled devices.

## Workload sketches

### CPC corner-flow ADI heat problem

Represent the 9×9 lattice as cards with grid coordinates and values. The
45 active points form the stepped domain shown in Figure 6; the remaining
locations represent the boundary, ghost points, or the cut-out. Treat
zero-flow sides as Neumann boundaries, not as fixed zero values. This is a
steady heat-flow problem, so the ADI parameter controls iteration and is not
a physical reservoir time step.

An ADI iteration consists of two explicit passes:

1. Read the current grid in row order and solve each horizontal tridiagonal
   line, including the fixed-temperature boundary contributions.
2. Punch the half-step values, sort or reorder the output, and reload them in
   column order.
3. Solve the vertical lines and punch the completed iteration deck.
4. Pause for an operator convergence check before another pair of sweeps.

Use the Thomas algorithm as a sequence of bounded recurrence operations; do
not call `numpy.linalg.solve` in the simulated workload. Start with the
documented eight-point maximum line for this example. Do not substitute the
separate 14×14 square-grid experiment discussed elsewhere in the retrospective;
it is not this corner-flow workload.

The existing [2×3 ADI example](../adi/adi.py) remains a quick numerical smoke
test. The [45-point reconstruction](../adi/corner_flow_reconstruction.py) is
the initial CPC ADI target. Neither NumPy implementation is the constrained
execution engine.

### PFI simplex problem

Use Symonds's maximum-profit refinery running plan as the fixed model. It
chooses among five crude operations, subject to four crude-supply constraints
and four product limits. In a standard-form representation, the five
operation variables plus eight slack variables give thirteen variables and
eight constraint rows. Keep the original constraint coefficients as an
immutable input deck and represent basis changes as eta records; do not
materialize the full basis inverse in the simulated workload.

- **FTRAN** streams the eta deck in forward pivot order to transform a column.
- **BTRAN** applies the transposed eta operations in reverse pivot order to
  compute pricing information for the refinery operations.
- Use those prices to select an improving operation, then use the transformed
  direction and ratio test to find the limiting crude supply or product
  target.
- A physical deck-flip event can implement the reverse pass, but whether a
  particular historical setup could reuse cards without repunching is
  unresolved and must not be inferred from the mathematics alone.
- Track the selected operations, basis changes, eta-deck growth, number of
  passes, arithmetic work, and numerical drift. Derive and document the
  refinery model's pivot sequence rather than carrying over the widget
  example's four pivots or bound-variable rules.

The current [simplex solver](../simplex/simplex.py) is a dense tableau
implementation of the refinery model and provides the initial numerical
reference; its tableau updates are not a PFI implementation. The existing
[staged Python PFI examples](../simplex/pfi-python/) use a separate
widget-production model. They can inform the PFI algorithm and staged
explanations, but their inputs and outputs are not the refinery reference.

## Suggested implementation order

1. **Keep the present demo stable and add the smoke test.** Treat the one-card
   multiply trace as the introductory example, then use Feynman's algebra
   problem to check iterative arithmetic before the main workloads.
2. **Freeze the two reference cases.** Record the Symonds refinery data and
   tableau solution, along with the ADI reconstruction's grid, boundary
   conditions, and converged solution. Preserve the ADI reconstruction caveat.
3. **Build only the required deterministic deck layer.** Add sequential
   input, punched output, sorting/reversal, reload, pass counts, and operator
   pause/resume states. Do not add random jams yet.
4. **Enforce the selected storage profile.** Add fixed-capacity words and
   per-operation numeric rounding; reject either workload if it exceeds the
   configured resources.
5. **Implement the corner-flow ADI workload.** Exercise its 9×9 lattice,
   eight-point line limit, no-flow boundaries, row-to-column reordering, and
   convergence check. Compare against the Python reconstruction.
6. **Investigate and implement the elliptical ADI quarter-domain.** Add the
   register-labeled grid, symmetry and reflection boundaries, source and
   fictitious outer-boundary handling, and short-line card sweeps only after
   the 1955 stencil and Figure 8 layout are verified. Preserve every
   numerical result as a reconstruction until primary-source values exist.
7. **Implement the PFI workload.** Walk through the refinery pivots, eta-deck
   growth, FTRAN/BTRAN order, pricing, and ratio test. Compare the final plan
   and profit with the tableau-based refinery solver.
8. **Add operational friction.** Introduce operator time estimates and
   deterministic, opt-in jams, misordered cards, and checkpoint recovery.
   General reservoir models and arbitrary simplex problems remain later work.

## Validation and open assumptions

Before calling the simulator historically faithful, resolve these points:

- The cited 56 ten-digit words appear to combine the Humble 418's eight
  counters with three 941 units of 16 words each. Model those as distinct
  devices; do not silently count the 605's internal working units as part of
  this total.
- The selected ADI figure's longest line is eight points. The separate
  14×14 square-grid run is a different historical case; do not use it to set
  this workload's dimensions or memory claims.
- The Symonds refinery model and its tableau solution establish a downstream
  application and mathematical reference, but not the physical RAND card
  layout or exact CPC operations for a PFI implementation.
- The 1990 retrospective supplies the ADI corner geometry, grid numbering,
  and boundary types. Confirm any claims about the original numerical
  sequence against the cited 1955 paper before presenting those values as
  historical results.
- The Type 604 manual's stated card rate must not be copied to the
  412/418–605–527–941 profiles without independent support.
- Validate the proposed physical deck reversal, card orientation, sorter
  sequence, and reuse-without-repunch details against the relevant RAND and
  Humble operating accounts.
- Specify whether the simulated arithmetic is fixed-point, decimal
  floating-point, or a particular plugboard-emulated format. Record rounding
  at each operation so drift is measurable and repeatable.

Focused tests should check storage-capacity failures, access order, deck
reversal/sorting, exact pass and card counts, and deterministic checkpoint
recovery. For numerical checks, compare the PFI refinery plan and profit with
the tableau reference and the 45 active ADI values with the reconstruction,
while separately asserting that the simulated workloads only access data
through modeled devices.
