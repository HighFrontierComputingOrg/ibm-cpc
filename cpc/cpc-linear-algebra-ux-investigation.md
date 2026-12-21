# CPC Linear-Algebra User Experience: Investigation

## Question and recommendation

How can a learner understand linear algebra by working through the CPC's ADI
and PFI problems, without having to understand the entire machine or both
algorithms up front?

Treat the simulator as a guided explanation with an inspectable machine trace,
not as a hardware emulator that happens to display numbers. For every
important step, connect three things:

1. **The problem:** what is being solved and why this step is needed.
2. **The mathematics:** which values or relationships change.
3. **The CPC process:** which cards, storage locations, and wired operations
   carry out that change.

Use the same interaction pattern for both problems, while letting each
problem's natural visual explanation lead: a grid and line sweep for ADI; a
tableau, basis, and pivot for PFI.

Frame them as two sides of the oil industry: ADI explores an upstream
reservoir-related heat-flow calculation, while PFI optimizes a downstream
refinery running plan. They are independent historical examples that share a
CPC, not one calculation whose output feeds the other.

## Learning goals

After working through the examples, a learner should be able to:

- explain how a row or column line solve contributes to the ADI grid solution;
- describe a simplex pivot as a basis change and recognize how eta factors
  record that change;
- follow FTRAN and BTRAN as ordered transformations, rather than treating
  them as unexplained acronyms;
- recognize the upstream reservoir-modeling and downstream refinery-planning
  contexts, without mistaking the two examples for a coupled model;
- see how limited working storage, sequential card decks, and operator steps
  shape the calculation; and
- distinguish mathematical results from modeling choices or uncertain
  historical details.

The experience should emphasize understanding one consequential operation
at a time, rather than presenting a full algorithm trace and asking the learner
to infer what happened.

## Recommended learner journey

1. **Meet the CPC through one card.** Keep the existing multiplication demo
   as a short orientation to card input, panel control, calculation, and
   output. Avoid introducing storage limits and every machine component in
   this first moment.
2. **Choose a problem.** Offer ADI and PFI as separate, named paths, each
   with a one-sentence description and a small preview of its mathematical
   object. Recommend ADI first for learners who benefit from a spatial
   picture; allow learners to start with PFI directly.
3. **Work through a small step.** Begin with one ADI line solve or one PFI
   pivot. Let the learner inspect the input, follow the calculation, and see
   what is written to the next deck.
4. **Reveal the full workload gradually.** Add sweeps and pivots one at a time,
   connecting each to the accumulated solution or basis state. Offer a
   complete run only after the learner has seen a representative step.
5. **Compare and reflect.** Show the reference result next to the simulated
   result, explain any difference due to rounding or model assumptions, and
   summarize what the CPC's constraints made visible.

The Feynman repeated-squaring example is useful as a core arithmetic smoke
test. It could also be offered as an optional short "rounding and repeated
operations" activity, but it should not be a prerequisite for the ADI or PFI
lessons: it is not itself one of the linear-algebra workloads.

## Oil-industry through-line

Give learners a short shared introduction: the CPC can help study different
parts of an oil business, but each problem asks a different mathematical
question.

- **Upstream — ADI:** how does a field-like geometry affect a heat-flow
  distribution? The selected CPC example is a reconstructed steady
  heat-flow-around-a-corner problem related to reservoir modeling; it is not a
  complete oil-reservoir simulator.
- **Downstream — PFI:** which refinery operations should be run, and at what
  levels, to maximize profit without exceeding crude supplies or product
  limits? Use Symonds's refinery running-plan problem as the application.
- **Later ADI expansion:** show the elliptical quarter-domain after the
  corner-flow learner can follow line sweeps. The ellipse adds reflection
  boundaries, a source stencil, and fictitious exterior points. Keep it
  clearly separate from a claim that the repository reproduces the 1955
  table; see [the elliptical reservoir investigation](../adi/elliptical_reservoir_investigation.md).

Show this contrast at the problem-selection screen and revisit it in each
problem's conclusion. Avoid implying that the reservoir result is an input to
the refinery optimization; the examples share historical and machine context,
not data or a combined workflow.

## A shared step-by-step presentation

Keep the mathematical and machine explanations synchronized. A step should
answer these questions without requiring the learner to know the code:

| View | What it should make clear |
|---|---|
| **Goal** | What question is this step answering? |
| **Math** | Which equation, vector, line, basis, or pivot is active? |
| **CPC** | Which deck is read, which operation is wired, and where does output go? |
| **Result** | What changed, what stayed fixed, and what should the learner notice? |
| **Progress** | Where are we in the sweep or pivot sequence, and what comes next? |

Use a persistent, plain-language status such as “Reading row 3,” “Solving
this line,” or “Updating the basis.” Introduce technical terms beside their
first use; for example, explain that an **eta factor** records one basis
update, and that **FTRAN** applies those updates forward to a column.

An illustrative step might look like this:

```text
ADI — horizontal sweep, row 3 of 7
Why: update this row while using the current values above and below it.
Math: solve the tridiagonal line system for the active points in this row.
CPC: read row cards -> solve line -> punch half-step values.
Notice: these are intermediate values; the column sweep follows.
```

The equivalent PFI step should use the same structure, but name the entering
column, candidate leaving row, eta factor, and effect on the basis. Avoid
showing a bare stream of low-level arithmetic or card events without this
explanation.

## ADI: make the grid and sweeps visible

The ADI problem is a natural first lesson because its spatial structure can be
seen before the numerical method is introduced.

- Start with the reconstructed nine-by-nine lattice. Distinguish active
  unknowns, fixed-temperature boundary points, no-flow boundaries, and the
  cut-out using both labels or patterns and color.
- Let the learner select a horizontal or vertical line. Highlight that line
  and show the one-dimensional tridiagonal system it produces; reveal the
  row/column sweep as a sequence of these smaller solves.
- Explain the boundary contribution at the selected line, especially how a
  no-flow edge differs from a fixed zero temperature.
- Show the current values, the line solution, and the updated grid together.
  Keep the half-step grid visibly separate from the completed iteration.
- Make the card workflow legible: row-ordered input, punched half-step
  output, reordering or sorting, then column-ordered input. Pause at this
  transition so the learner can see why reordering is needed.
- Show convergence as a measured change between iterations, not as an
  unexplained “done” message.

Keep the reconstruction caveat visible: its geometry and boundary types
follow the cited figure, while its initial guess and iteration parameter are
reconstruction choices. Label this as a steady heat-flow example; do not make
the parameter look like a physical reservoir time step.

## PFI: make the basis update visible

PFI is more abstract than ADI, so introduce it through Symonds's
[maximum-profit refinery running plan](../simplex/readme.md#simplex-and-refinery-modeling),
then expose matrix operations only as they become useful.

- Begin with the five refinery operations, four crude-supply limits, four
  product limits, and weekly-profit objective. Show which products each
  operation yields before introducing the basis.
- Identify basic and nonbasic variables in a stable, readable way. Explain
  that a pivot changes the current set of basic variables while preserving
  the model's constraints.
- Present the sequence from ordinary tableau updates to the product-form
  inverse: show how eta factors record basis changes, then use FTRAN to
  transform a candidate operation and BTRAN to compute pricing information.
  Explain what each operation contributes before introducing its acronym.
- For a pivot, show the selected entering variable, candidate leaving row,
  ratio-test result, and new basis. Keep the before-and-after basis visible.
- Show the eta deck growing by one factor per pivot. For FTRAN, animate or
  step through factors in forward order; for BTRAN, make the reverse order
  explicit and explain that the operations are transposed.
- Separate mathematical reverse order from historical machine claims. A
  physical deck flip is a proposed interaction, but its exact historical
  realization remains an open question in the proposal.
- Allow the learner to inspect the compact eta representation alongside the
  corresponding basis change, rather than requiring them to understand all
  stored values at once.

The existing six staged PFI scripts use the widget-production example. They
can inform the explanation of the algorithm, but they are not the refinery
problem and their pivots or numerical outputs must not be presented as
Symonds's. The learner-facing PFI path should use a PFI formulation of the
Symonds model and compare its result with the repository's existing
[tableau-based refinery solver](../simplex/simplex.py). Preserve the staged
algorithm views as optional detail rather than requiring learners to run six
separate scripts.

## Interaction and presentation principles

- **Use progressive disclosure.** Default to one current operation and its
  purpose. Let an “inspect details” action reveal registers, card columns,
  arithmetic traces, or the full tableau.
- **Keep controls few and reversible.** Start, pause, step, reset, and switch
  between math and machine emphasis are enough for the first experience.
- **Prefer stepping to spectacle.** Animation can show card movement or a
  changing grid, but every animated state should also be available as a
  static, readable snapshot.
- **Keep a compact run history.** Show completed sweeps or pivots and their
  outputs so users can relate a local step to the whole calculation.
- **Use plain labels before abbreviations.** Say “transform a column
  (FTRAN)” and “compute prices by transforming a row (BTRAN)” on first use.
- **Make precision observable.** Explain which values are stored and rounded,
  and distinguish displayed digits from internal values.
- **Support access without color or motion.** Use symbols, labels, and tables
  in addition to color; provide keyboard stepping, reduced-motion behavior,
  and text descriptions of diagrams.
- **Never imply unsupported historical precision.** Show profile assumptions
  and unresolved hardware details as such; do not import the Type 604 card
  rate into the target CPC profile without evidence.

## Suggested first experience

A useful first release can stay textual and still be approachable:

1. Show a short problem introduction and the initial grid or tableau.
2. Explain the next operation in one or two sentences.
3. Let the learner step through that operation with a math summary and a CPC
   event trace side by side.
4. Pause at meaningful boundaries: after an ADI half-step, after a completed
   iteration, and after each PFI pivot.
5. Compare the final values with the appropriate Python reference—the ADI
   reconstruction or Symonds tableau solution—and list any assumptions that
   affect the comparison.

This can be implemented as a clear terminal replay before committing to a
graphical interface. The important design decision is the synchronized
explanation and inspectable state, not the presentation technology.

## How to tell whether it is understandable

After a short guided run, a learner should be able to answer:

- In ADI, why does the grid need both a row sweep and a column sweep?
- Which values are fixed boundary data, and which are unknowns being solved?
- In PFI, what changes when a variable enters the basis?
- Why does FTRAN read eta factors forward while BTRAN uses reverse order?
- Which part of the trace represents mathematics, and which part represents
  CPC card handling?

If a learner can only repeat the displayed numbers, add context at the step
where the concept first appears rather than adding more output or animation.
The experience succeeds when the learner can explain why a step occurs and
what its result means.

## Decisions to defer

- Whether the first polished interface is a terminal walkthrough, notebook,
  or graphical application.
- Whether to include quizzes, hints, or learner-selected numeric values.
- How much low-level plugboard wiring and card layout to expose by default.
- Whether users can choose between a clean mathematical view and a more
  historically detailed operator view.

Defer these choices until the guided ADI and PFI sequences have been tested
with readers; none should block a useful first step-by-step experience.
