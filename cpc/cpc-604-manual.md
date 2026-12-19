# Type 604 Manual: Companion Notes

This note summarizes the Type 604-specific details in
[`cpc-604-manual.pdf`](cpc-604-manual.pdf). It is a companion reference for
that manual, not a revision of the broader CPC proof-of-concept in
[`cpc-environment-poc.md`](cpc-environment-poc.md). The Type 604 manual
describes one machine configuration and should not be used to replace the
separate CPC/Model A1 scope of that POC.

## Source and reading guide

The source is *IBM Electric Punched Card Accounting Machines: Principles of
Operation — Electronic Calculating Punch, Type 604*, Form 22-J279-2,
copyright 1945 and 1949. Page references below are the printed page numbers.

| Pages | Topics |
|---|---|
| 5–9 | Machine units, card stations, calculator sections, operating controls |
| 11–12 | Planning chart and the separate punch/calculator control panels |
| 13–18 | Crossfooting, multiplication, factor storage, counter, overflow |
| 19–25 | Group multiplication, division, successive calculation, storage assignment |
| 29–47 | Multiplication/division checking and factor/quotient expansion |
| 48–56 | Summary punching and sign control |
| 64–69 | Gang punching, calculator capacity, control-panel hub summary |

## Type 604 machine overview

- **Punch and calculator are separate connected units:** an IBM Type 521
  punch unit and a Type 604 electronic calculating unit.
- **The card passes three stations:** first reading, punching, and second
  reading. The 521 punches all 80 columns simultaneously. This layout lets
  the machine read factors, punch results, and optionally reread/check cards
  as cards move continuously through the stations.
- **The electronic calculator has six main sections:** factor storage,
  general storage, multiplier-quotient (MQ), a 13-position counter, a shift
  unit, and a program unit.
- **Factor and general storage each contain four units:** two 3-position and
  two 5-position units. Factor storage supplies calculation operands but is
  not a direct punch source. General storage can retain calculation results
  for later use or punching.
- **The MQ is a 5-position unit:** it holds the multiplier for multiplication
  and develops the quotient for division. It is not punched directly.
- **Arithmetic is performed in the 13-position counter.** Transfers between
  calculator units use a shared 8-position channel. The shift unit can shift
  a transfer one to five positions to the left; a separate path carries the
  sign.

## Sequencing and arithmetic

- The punch and calculator have separate wired control panels. On the
  standard machine, calculation advances through 20 sequential program steps
  for each card. Each step has three independent control outlets; wiring,
  selectors, and suppression determine the actions taken. The manual's 604
  sequence should not be conflated with the 60 program levels described for
  the Type 605 in the separate 1954 Model A1 manual.
- Basic multiplication is an 8-digit multiplicand times a 5-digit
  multiplier, yielding a 13-digit product. The manual describes this as
  repeated addition. Basic division uses an 8-digit dividend and divisor
  with a 5-digit quotient, and is described as repeated subtraction.
- Decimal placement is controlled by how factors are wired and shifted.
  Half adjustment can add or subtract a 5 into a selected counter position.
  The manual also describes storage assignments that combine units to hold
  wider 6- and 8-digit values.
- The manual states a nominal rate of 100 cards per minute. It describes up
  to 21 digits read and 29 punched, with input capacity expandable to 37
  digits by reducing output positions.

## Checks and additional capabilities

The manual describes double-punch and blank-column detection, zero-balance
checking, product-overflow detection, and an unfinished-program stop.
Depending on the condition and panel wiring, the machine can stop or offset a
card in the stacker.

Additional worked examples include group multiplication, successive
calculations, multiplication and division checks, factor and quotient
expansion, summary punching, sign control, payroll calculations, and gang
punching. These are Type 604 capabilities documented by this manual; they do
not by themselves define the scope of the broader CPC POC.
