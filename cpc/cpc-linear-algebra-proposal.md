# CPC Linear-Algebra Simulator: Proposal

## Purpose

This proposal explores extending the [CPC environment POC](cpc-environment-poc.md)
from a small card-driven calculation into a hardware-constrained simulator for
two historical workloads:

- RAND's product-form-of-the-inverse (PFI) simplex work.
- Humble Oil's alternating-direction-implicit (ADI) reservoir calculations.

The existing [one-card multiplication demo](demo.py) should remain the
introductory example and a smoke test. These workloads would be separate
programs running on a shared CPC execution and card-handling model. This
proposal concerns the CPC configuration described by the 412/418, 605, 527,
and 941 references—not the separate Type 604 and 521 machine in
[`605-vs-604.md`](605-vs-604.md).

## Scope change

The current POC describes a behavioral teaching model: it uses abstract card
records, models selected machine cycles and panel actions, and defers a
physical card layout and detailed electromechanical behavior. The proposed
extension would add explicit resource limits, sequential decks, sorting and
reversal, and operator-controlled pass boundaries. That is a substantial
scope increase, so it should be introduced in layers rather than folded into
the current multiply demo.

| POC area | Proposed effect |
|---|---|
| Machine configuration | Add named profiles for the RAND and Humble installations instead of treating every CPC as one hardware layout. |
| Working storage | Model addressed devices and their capacities, not a single unlimited host-language matrix or a flat pool of interchangeable words. |
| Card I/O | Promote cards, decks, stackers, readers, and sort/reverse/reload operations to explicit machine objects. |
| Program control | Restrict workload behavior to configured panel actions and observable selector/branch signals. |
| Algorithms | Implement ADI and PFI as separate workload programs that use the same constrained machine interface. |
| Operations | Add card/pass counts and explicit operator steps first; make timing and mechanical faults optional, profile-driven layers. |

## Proposed architecture

```text
               ADI workload                 PFI simplex workload
             row/column sweeps               FTRAN/BTRAN pivots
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
silently bypass the device model by looping over an in-memory 2D array.
Reference arrays can still be used by tests and comparison tools.

## Workload sketches

### Humble Oil ADI

Represent grid values as cards with row, column, time-step, and value fields.
An ADI iteration consists of two explicit passes:

1. Read the current grid in row order and solve each horizontal tridiagonal
   line.
2. Punch the half-step results, pass them through a modeled sorter or deck
   reordering step, and reload them in column order.
3. Solve the vertical lines and punch the completed time-step deck.
4. Pause for the operator's convergence check before beginning another
   iteration or accepting the next time-step deck.

Use the Thomas algorithm as a sequence of bounded recurrence operations; do
not call `numpy.linalg.solve` in the simulated workload. The notes' estimate
of four words per node implies 14 nodes from a 56-word budget, but this should
be treated as a proposed upper bound until the exact live values, scratch
space, boundaries, and deck layout are reconciled with the historical
program.

The current [ADI implementation](../adi/adi.py) solves whole NumPy arrays and
is useful as a numerical reference for small cases, not as the constrained
execution engine.

### RAND PFI simplex

Represent the original sparse constraint matrix as an immutable input deck.
Each pivot appends an eta record (pivot row/value and the required eta
entries) to an inverse deck; do not materialize the full basis inverse in the
workload.

- **FTRAN** streams the eta deck in forward pivot order to transform a column.
- **BTRAN** applies the transposed eta operations in reverse pivot order to
  compute pricing information.
- A physical deck-flip event can implement the reverse pass, but whether a
  particular historical setup could reuse cards without repunching is a
  source question, not implied by the mathematics alone.
- Track the growing eta-deck length, number of passes, arithmetic work, and
  numerical drift. A periodic reinversion or inspection can be a modeled
  operator procedure if supported by the selected profile.

The current [simplex solver](../simplex/simplex.py) is a dense tableau
implementation. The eta/FTRAN/BTRAN examples in
[`simplex/pfi-1968-alp-octave/readme.md`](../simplex/pfi-1968-alp-octave/readme.md)
and its [Python counterpart](../simplex/pfi-1968-alp-python/) offer algorithmic
prior art, but their tape is represented in memory rather than as a physical
card deck.

## Suggested implementation order

1. **Keep the present demo stable.** Treat its one-card multiply trace as the
   smallest working machine example, not as the foundation for algorithm
   arrays.
2. **Verify profiles and numerical rules.** Confirm the RAND and Humble
   hardware combinations, storage inventories, number formats, card formats,
   and rates from primary sources.
3. **Build the deterministic deck layer.** Add sequential input, punched
   output, sorting, reversal, reload, explicit pass counts, and operator
   pause/resume states. Do not add random jams yet.
4. **Enforce the storage map.** Add fixed-capacity words and per-operation
   numeric rounding; reject a workload that exceeds its selected profile.
5. **Pilot ADI.** Use a small grid to exercise line bounds, row-to-column
   reordering, working-set limits, and pass accounting.
6. **Add PFI.** Exercise eta-deck growth, forward FTRAN, reverse-order BTRAN,
   pivot control, and reinversion/inspection policy.
7. **Add operational friction.** Introduce operator time estimates and
   deterministic, opt-in jams, misordered cards, and checkpoint recovery.

## Validation and open assumptions

Before calling this historically faithful, resolve these points per machine
profile:

- The cited 56 ten-digit words appear to combine the Humble 418's eight
  counters with three 941 units of 16 words each. Model those as distinct
  devices; do not silently count the 605's internal working units as part of
  this total.
- The 14-node line limit follows from the notes' four-words-per-node
  calculation. Verify the actual live-storage requirement and test the
  boundary at 14 and 15 nodes.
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
recovery. For numerical checks, compare small ADI and PFI cases to the
repository's existing mathematical implementations while separately
asserting that the simulated workloads only access data through their
modeled devices.
