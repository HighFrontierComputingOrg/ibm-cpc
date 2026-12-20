# IBM Card-Programmed Electronic Calculator (CPC)

This project brings together source material and a proposed proof of concept
for exploring the IBM Card-Programmed Electronic Calculator. The CPC
environment is not implemented yet: the design note describes a possible
small behavioral model.

## Historical references

- [`604-manual.pdf`](604-manual.pdf) — *Principles of Operation:
  Electronic Calculating Punch, Type 604* (Form 22-J279-2), the detailed
  operating manual summarized in the companion Type 604 notes.
- [`cpc-overview.pdf`](cpc-overview.pdf) — a 1951 overview of the CPC.
- [`cpc-principles.pdf`](cpc-principles.pdf) — the 1954 *Principles of
  Operation* manual for a separate Model A1 configuration using Types
  412–418, 605, 527, and 941; it is not the hardware reference for the Type
  604.

These sources describe different historical configurations. The broader CPC
POC follows the 1951 overview and the 1954 Model A1 manual; the Type 604 manual
is covered separately in its companion notes.

## A quick conceptual demo

Imagine one card with two fields, `A = 12.50` and `B = 4.00`, wired for a
multiplication:

```text
       Card: A=12.50, B=4.00
                  |
                  v
       +----------------------+
       | 412 staged card read | <--- control/selectors, then factor fields
       +----------------------+
                  |
                  v
       +----------------------+       Plugboard panels
       | 605 factor storage   | <----- choose transfers and program steps
       | 605 counter          |
       +----------------------+
                  |
             A x B = 50.00
                  |
                  v
          Configured output
          (print or punch)
```

In short: the card supplies values, the wired panel supplies the sequence,
and the 605 counter holds the calculation result. The trace might read:

```text
card=17  stage=READ_CONTROLS
card=17  stage=READ_FACTORS  A=12.50 B=4.00
card=17  level=2 exit=A      op=MULTIPLY counter=50.00
card=17  stage=READOUT       result=50.00
```

This is just a sketch of the POC's first vertical slice—not a claim about
physical timing or a complete card layout. 941 storage and multi-card
processing can come later.

Run the working sketch with:

```sh
python3 cpc/demo.py
```

The script uses the sample card above and prints the trace and result. Its
two-decimal output is specific to this sketch, not a universal CPC scale.
Install the test extra with `python3 -m pip install -e '.[test]'`, then run
the focused tests with `python3 -m pytest -q`.

## CPC environment proof-of-concept design

[`cpc-environment-poc.md`](cpc-environment-poc.md) proposes a minimal Python
behavioral model of the broader CPC environment, based on the 1951 overview
and the 1954 Model A1 manual. Its 412/605/941 design scope is distinct from
the Type 604 manual.

[`605-vs-604.md`](605-vs-604.md) separately summarizes the Type 604
manual's machine architecture, card path, arithmetic, controls, and
capabilities. It is supplementary reference material and does not revise the
broader POC.

[`cpc-linear-algebra-proposal.md`](cpc-linear-algebra-proposal.md) scopes an
initial card- and storage-constrained simulator to a PFI treatment of
Symonds's downstream refinery running-plan problem and the reconstructed
nine-by-nine CPC ADI corner-flow heat problem. It is a design proposal, not
implemented behavior.

[`cpc-linear-algebra-ux-investigation.md`](cpc-linear-algebra-ux-investigation.md)
investigates a guided, step-by-step learner experience for the ADI and PFI
problems.

The POC deliberately excludes low-level hardware timing, a graphical
plugboard, complete physical card encoding, and claims of exact historical
equivalence. The broader POC remains a design document; the small runnable
script demonstrates only the one-card multiply slice, while the proposed full
machine modules and examples have not been built.

## `msc/` numerical examples

The [`msc/`](msc/) subfolder contains exploratory Python examples for repeated
complex squaring and matrix inversion, with a local guide in
[`msc/readme.md`](msc/readme.md). These are numerical demonstrations, not
components of the CPC environment.

## Links

https://www.columbia.edu/cu/computinghistory/cpc.html

https://ed-thelen.org/comp-hist/IBM-604.html 

https://nzeldes.com/article/pluggableunits/ 

https://www.piercefuller.com/collect/ibmpu/index.html 
