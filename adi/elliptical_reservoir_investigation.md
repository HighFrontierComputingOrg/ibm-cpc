# Elliptical Reservoir ADI Investigation

## Scope

This report investigates Figure 8, “Flow in elliptical reservoir,” from
Donald Peaceman’s 1990 retrospective. It is the proposed third and final
CPC ADI workload to examine after the existing small ADI and reconstructed
corner-flow examples.

The result described here is an interpretation of the figure supplied for
this investigation and the related 1990 retrospective. It is not a claim that
the repository contains the original 1955 numerical tables or equations.
The paywalled Douglas and Peaceman (1955) article is not treated as locally
verified source material.

## Why this problem matters

The elliptical reservoir is historically significant because it is one of
Douglas and Peaceman’s first non-square, irregular-domain problems to be
solved on the IBM Card-Programmed Calculator. It moved ADI from a rectangular
heat-flow teaching geometry toward actual reservoir-engineering geometry:

- the exterior boundary is curved and no-flow;
- the wells produce an unequal source/sink pattern;
- symmetry reduces the mathematical domain; and
- a Cartesian grid and ADI sweeps still provide the principal arithmetic.

The method is therefore a strong bridge between the existing corner-flow
example and a more reservoir-specific learner experience. It should remain
an ADI problem, not a complete reservoir model: no multiphase flow, time-varying
pressure, production control, or geological heterogeneity is indicated.

## Historical reconstruction

Peaceman and Jim Douglas, Jr. solved a steady-state, two-dimensional
elliptical reservoir on the CPC. The ellipse has no-flow around its exterior.
Four wells occur as symmetric opposites:

| Region | Wells | Role |
|---|---|---|
| Right half | A and B | Inputs/sources |
| Left half | C and D | Outputs/sinks |

Double symmetry permits a quarter-system solution. The upper-right quadrant
containing well A is the practical domain. The lower and left portions of that
quarter are symmetry boundaries, so the learner should not interpret them as
the physical exterior of the full ellipse.

Figure 8 uses register-style two-digit labels for grid points. The tens digit
is a row number and the ones digit is a column number:

```text
11 12 13 14 15 16 17 18
21 22 23 24 25 26 27 28
31 32 33 34 35 36 37
41 42 43 44 45 46
51 52 53 54 55
61 62 63 64
71 72 73
```

This layout is a visual reconstruction rather than proof of the exact point
set or label orientation used in every printed source. In particular, labels
are register identifiers in the report's interpretation, not ordinary array
indices.

## Boundary conditions and grid treatment

The Figure 8 description implies the following quarter-domain treatment:

1. **Left vertical symmetry axis:** set the potential to `T = 0` along the
   axis represented by points 11, 21, 31, 41, 51, and 61.
2. **Bottom horizontal symmetry axis:** use reflection rather than fixed
   exterior values. The reported reflection row 21–28 lies below Row 1
   11–18 and mirrors it across the horizontal centerline.
3. **Source well A:** place a source in the cell or stencil surrounding
   points 23, 24, 33, and 34. It belongs to the four-point region closest
   to the source, not to a separate full-pressure boundary condition.
4. **Curved no-flow boundary:** points 19, 29, 38, 48, 57, 65, 71, 72, and
   73 are exterior or fictitious points used to represent the ellipse across
   the Cartesian mesh.

For a no-flow outer boundary, the normal derivative is zero. A reconstruction
should implement that condition by reflecting values across the boundary or
by assigning the corresponding fictitious point as a neighbor according to
the documented stencil, rather than by assigning a fixed zero potential.
The exact 1955 stencil coefficients for the irregular boundary are not
available in this repository and should not be invented silently.

## Why the problem fit the CPC

The longest line in this grid is eight points: Rows 1 and 2 contain 11–18
and 21–28. This is small enough for the quarter-domain ADI line sweeps to fit
the CPC's resource constraints:

- model only one active tridiagonal line at a time;
- keep a small set of active values and recurrence coefficients in working
  storage;
- punch the intermediate row results;
- reorder or reload the card deck for the perpendicular sweep; and
- repeat with selected ADI iteration parameters until convergence.

The 56-word CPC storage claim and roughly five floating-point operations per
second are broad historical constraints, not enough evidence to specify exact
register allocation for Figure 8. A modern reconstruction should expose
selected profile assumptions instead of presenting all arithmetic as a
literal historical card program.

## Mathematical approach

Each complete ADI iteration should contain two half-sweeps:

1. **Horizontal sweep:** solve short tridiagonal systems across each active
   row, including source terms and boundary/fictitious-point contributions.
2. **Row-to-column reordering:** punch and rearrange intermediate values
   because vertical lines are in a different card order.
3. **Vertical sweep:** solve the corresponding column systems.
4. **Convergence check:** compare the largest active-node change over a
   completed ADI iteration and stop at a declared tolerance.

The standard Thomas algorithm is appropriate for these line systems. A CPC
demonstration should show the line order, active coefficients, boundary
contributions, source contribution, punched intermediate deck, and
reloaded column deck. It should not call a general host in-memory matrix
solver from inside the modeled workload.

## Symmetry and source representation

A useful reconstruction should represent the quarter-domain with:

- active unknown grid nodes;
- fixed symmetry-axis nodes where `T = 0`;
- reflection neighbors along the horizontal axis;
- no-flow or fictitious outer-boundary neighbors;
- a four-node source stencil for well A; and
- separate source strength and grid spacing parameters.

The source is not merely an active value initialized to one. It is a forcing
term in the governing discrete equation. The strength and sign convention
must be documented separately from the source stencil.

## Why a reconstruction is appropriate

The repository can support a credible structural reconstruction even where
the exact published numbers are unavailable:

| Component | Status |
|---|---|
| Elliptical geometry | Supported by the supplied Figure 8 description and should be checked visually against the local Peaceman PDF |
| Quarter-system symmetry | Supported description |
| Vertical `T = 0` boundary | Supplied as the left-axis condition |
| Horizontal no-flow reflection | Supplied as reflection points |
| Source at well A | Supplied as a four-point-center interpretation |
| Outer fictitious-point labels | Supplied point list; stencil coefficients remain to verify |
| Initial values | Not established by this repository |
| ADI iteration parameters | Not established as original Figure 8 values |
| Converged numerical table | Not available locally |
| Exact 1955 card program | Not established |

## Proposed implementation target

The first elliptical-workload implementation should be a modern numerical
reference followed by a constrained CPC-style execution model.

### Reference layer

The Python reference should:

1. construct the quarter-domain masks and register labels;
2. represent active nodes, symmetry nodes, no-flow nodes, and the source
   stencil explicitly;
3. solve each horizontal and vertical line with banded tridiagonal logic;
4. accept a source strength and ADI iteration parameter as declared
   reconstruction inputs;
5. report convergence in ADI iterations and maximum active-node change; and
6. compare against an independent direct Laplace solve or an independently
   assembled matrix for the same stencil.

The direct solve is a verification tool, not a substitute for the ADI workload.

### CPC-style layer

The constrained execution layer should:

- expose 11–18 and 21–28 as eight-point row lines;
- stream cards through row and column decks;
- permit explicit deck punch, sort/reorder, reverse, and reload operations;
- hold only a bounded active line in working storage;
- use explicit half-step and completed-iteration states;
- pause at operator checkpoints; and
- log card counts, deck passes, arithmetic operations, and rounding drift.

Historical exactness should be gated by open assumptions rather than
silently filling gaps. The first implementation can be operationally faithful
in structure and explicitly marked as reconstructed.

## Relationship to the existing ADI work

The repository already has:

- a small ADI example for a 2×3 Laplace grid;
- a 9×9 reconstructed corner-flow problem; and
- a proposal and UX investigation that make ADI a CPC teaching workload.

The elliptical reservoir should not replace or be merged into those examples.
A reasonable progression is:

1. use the small grid to teach row/column ADI;
2. use the 9×9 corner-flow reconstruction to teach fixed boundaries,
   no-flow boundaries, and irregular active sets;
3. use the elliptical quarter-system to introduce symmetry, source terms,
   fictitious outer-boundary points, and a reservoir interpretation.

This progression keeps one new concept at each stage and gives the learner a
clear reason to move from abstract heat flow to oil-industry application.

## Open assumptions and verification work

Before treating any numerical result as historical, verify:

- the exact register/grid drawing and label sequence in Figure 8;
- the well and source convention at points 23, 24, 33, and 34;
- the sign and magnitude convention for a source;
- the stencil used for each curved no-flow boundary cut;
- the reported exterior/fictitious points and their neighbor relationships;
- whether the left and lower boundaries are exact symmetry conditions or
  approximations to a physical boundary;
- whether the original ADI sequence used varying \(t\) parameters and which
  sequence was used;
- the original initial guess and convergence criterion;
- the exact 1955 equations and numerical tables; and
- the 1990 retrospective's description of register, card, and machine
  operation.

The 1955 article, its numerical tables, and the relevant Figure 8 image should
be the next primary sources to add. Until then, all ellipse solution values
in this repository should carry a “reconstruction” label.

## Suggested report outcome

The elliptical investigation should conclude with a tested, quarter-symmetry
reference grid and a source term, while avoiding claims about unknown
historical numbers. The CPC simulator can then demonstrate register labels,
short line solves, reflection boundary handling, card reordering, and
iterative convergence. It can also compare the elliptical case with the
corner-flow case and explain why both are ADI problems with different
boundary engineering.
