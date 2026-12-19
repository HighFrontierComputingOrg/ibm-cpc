# IBM Card-Programmed Electronic Calculator (CPC)

This folder brings together source material and a proposed proof of concept
for exploring the IBM Card-Programmed Electronic Calculator. The CPC
environment is not implemented yet: the design note describes a possible
small behavioral model.

## Historical references

- [`cpc-604-manual.pdf`](cpc-604-manual.pdf) — *Principles of Operation:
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

## CPC environment proof-of-concept design

[`cpc-environment-poc.md`](cpc-environment-poc.md) proposes a minimal Python
behavioral model of the broader CPC environment, based on the 1951 overview
and the 1954 Model A1 manual. Its 412/605/941 design scope is distinct from
the Type 604 manual.

[`cpc-604-manual.md`](cpc-604-manual.md) separately summarizes the Type 604
manual's machine architecture, card path, arithmetic, controls, and
capabilities. It is supplementary reference material and does not revise the
broader POC.

The POC deliberately excludes low-level hardware timing, a graphical
plugboard, complete physical card encoding, and claims of exact historical
equivalence. It is a design document only; the proposed environment modules
and examples have not been built.

## `msc/` numerical examples

The [`msc/`](msc/) subfolder contains exploratory Python examples for repeated
complex squaring and matrix inversion, with a local guide in
[`msc/readme.md`](msc/readme.md). These are numerical demonstrations, not
components of the CPC environment.

## Links

https://ed-thelen.org/comp-hist/IBM-604.html 

https://nzeldes.com/article/pluggableunits/ 

https://www.piercefuller.com/collect/ibmpu/index.html 
