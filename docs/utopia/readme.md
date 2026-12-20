# Sputnik, frequency shifts, and range rate tracking

This is a standalone satellite-tracking and navigation study in the
repository's 1960s/CDC 6600-era documentation track, not a CPC workload or a
CDC 6600 emulation. The historical account below identifies UNIVAC and IBM
7094 work; those machine attributions are preserved rather than recast as CDC
6600 executions. The included Python examples use synthetic data.

In the late forties, William Guier worked at Los Alamos using the computational modeling techniques developed by Richard Feynman, and with the IBM CPC hardware that had followed the CPC precursors used during the war. In the early fifties he joined John Wheeler’s thermonuclear simulation effort Project Matterhorn and worked at the National Bureau of Standards programming extensions of the Los Alamos methods on the newly completed Standards Electronic Automatic Computer, working seven nights a week on the machine. Meanwhile he had begun working at Johns Hopkins, and when Sputnik was launched in 1957 he used its newly acquired Univac mainframe to model the orbit determination accuracy achievable using the frequency shift tracking data his colleagues were gathering from Sputnik passes. From early in the effort, John O’Keefe collaborated on the effects of irregularities in the Earth’s gravity field, in particular the north-south hemispheric asymmetry O’Keefe had predicted and termed the pear-shaped effect. Guier’s work demonstrated that accurate orbit determination from a single satellite pass was possible, given processing of an entire horizon-to-horizon frequency shift curve and a nine-dimensional estimation space comprising the six classical orbital elements alongside three instrumental parameters.

In early 1958 Guier’s colleagues proposed inverting the problem. Rather than solving for an unknown orbital trajectory given a tracking station location, an observer at an unknown location could determine terrestrial coordinates from a known satellite orbital trajectory. Fixing the satellite orbital elements collapsed the dimensionality of the parameter space from nine unknowns down to five, with two geographic coordinates and three instrumental parameters, yielding very high observer location accuracy. The work rapidly evolved towards cooperative satellites broadcasting at two frequencies to cancel ionospheric delay and reduce the observer’s estimation problem to just three parameters: latitude, longitude, and local frequency offset. Computer simulations confirmed extraordinary positioning accuracy that directly addressed a pressing strategic requirement for Polaris submarines to determine their launch coordinates at sea within a few hundred feet without exposing themselves. The complete operational architecture of the Transit Navigation System was drafted over a single weekend, pairing a constellation of polar-orbiting satellites broadcasting stable dual frequencies encoded with predicted orbital elements, a ground tracking network solving the direct orbit-determination problem, and an injection station uploading refreshed orbit information so submerged submarines could compute global position fixes. Accepted immediately by the Navy, Transit joined early meteorological spacecraft as the first two operational satellite systems in the world.

For geodesy, Guier and his colleagues recognized that the Transit system provided the continuous, time-dense observations necessary to capture longitude dependent gravitational signatures. Pre-Transit satellites had already provided latitude dependent information concerning Earth’s equatorial bulge and north-south pear-shaped asymmetry, based on the slow, secular precession over months of a satellite’s orbital plane. Longitude dependent geodetic information remained elusive however, because the Earth rotates beneath the orbital plane and longitudinal mass anomalies exert rapid, periodic forces that reverse sign before the orbit can accumulate large positional deviations, producing sub-daily orbit perturbations of only a few tenths of a mile. Working with an IBM 7094, researchers introduced a rigorous data-compression and perturbation framework to extract the subtle longitudinal perturbations without overwhelming the computer’s limited core-memory. Rather than fitting gravity field parameters directly to raw data, they aggregated each satellite pass into two orthogonal geometric observables: the along-track residual, which reflected timing and velocity errors near the time of closest approach, and the slant-range residual, which captured radial and cross-track errors. With this data-flow and iterative least-squares modeling of the residuals using the 7094, by 1963 the Transit system was reliably mapping longitudinal Earth gravity features.

## Frequency shift and range rate

The [sputnik1.py](sputnik1.py) script demonstrates the principle with a deliberately
small straight-line model. It places the receiver at the origin and lets the
satellite pass at constant speed `v`, at a closest distance `r_ca` and time
`t_ca`. The resulting range is

```text
range(t) = sqrt(r_ca^2 + (v * (t - t_ca))^2)
```

Differentiating the range gives its range rate:

```text
range_rate(t) = v^2 * (t - t_ca) / range(t)
```

The script uses a first-order classical frequency shift approximation driven
by the range rate

```text
f_observed(t) = f_0 * (1 - range_rate(t) / c)
```

where `f_0` is the assumed transmitted frequency and `c` is the speed of
light. Before closest approach the range rate is negative and the modeled
frequency is above `f_0`; afterward the range rate is positive and the
frequency is below `f_0`.

This geometry is useful for seeing how the range rate shapes the received-
frequency curve for four parameters: carrier frequency, time of closest
approach, minimum range, and constant speed. It is not a full orbital model.
In particular, it leaves out
Earth's rotation and curvature, orbital acceleration, station coordinates,
atmospheric propagation effects, and transmitter frequency variation.

### Synthetic observations and fitting

The program creates 60 observations over a ten-minute interval from chosen
parameter values, then adds reproducible, zero-mean Gaussian noise with a
15 Hz standard deviation. These are synthetic data, not digitized recordings
from Sputnik 1.

`scipy.optimize.curve_fit` then adjusts the four model parameters to minimize
the squared frequency residuals. The initial parameter values are deliberately
approximate. Comparing the fit with the values used to generate the data is a
self-consistency check of this toy model; it is not an estimate of Sputnik
1's actual orbit and does not reproduce the historical orbit-determination
procedure.

## Station and constants

The [sputnik2.py](sputnik2.py) script builds on the range-rate idea in
[sputnik1.py](sputnik1.py), adding a rotating ground station, a simplified
two-body orbit model, and a least-squares fit of an initial satellite state.
Despite its historical labels, it does not process Sputnik 1 recordings or
reproduce the orbit determination. Its observations are generated by the script itself.

The script defines Earth's gravitational parameter, an Earth radius, rotation
rate, and the speed of light. Its station model uses a fixed latitude of
39.16 degrees and rotates that point about Earth's z-axis at the specified
rotation rate. Although a longitude of -76.90 degrees is declared, calls to
the station functions omit the `lon_0` argument, so the default longitude of
zero is used. Thus the code does not actually place its modeled station at
the stated APL longitude. It also uses a spherical Earth rather than a
geodetic station model.

### Orbit model and range-rate measurements

`propagate_orbit` takes an initial position and velocity vector. It computes
specific orbital energy, an eccentricity magnitude, and a mean motion, then
uses five Newton iterations to solve Kepler's equation at each requested
time. It constructs approximate satellite positions and velocities from
those quantities.

For each time, the script subtracts the station position from the satellite
position to get the line-of-sight vector `rho`. It projects relative
satellite/station velocity onto that vector to get range rate, then uses the
first-order frequency-shift approximation driven by range rate

```text
f_pred = f0 * (1 - range_rate / c)
```

The sign convention makes the modeled received frequency rise as the
satellite approaches and fall as it recedes.

This propagation is only illustrative, not a rigorous Keplerian state
propagator. In particular, it does not rotate orbital-plane coordinates
using a perifocal-to-inertial transformation: it combines
normalized initial position and velocity directly as coordinate axes. Its
velocity calculation, `cross(h, pos) / |pos|^2`, is purely tangential and
omits the radial component present on most points of an eccentric orbit.
Consequently, its positions and velocities should not be treated as a
physically accurate ephemeris.

### Synthetic observations and least-squares fit

The script sets a six-component initial state (`true_pos` and `true_vel`),
uses the same `propagate_orbit` function to generate a 15-minute arc of 45
frequencies, and adds Gaussian noise with an 8 Hz standard deviation. The
random generator is not seeded, so the observations and fit vary from run to
run.

It then gives `scipy.optimize.least_squares` a different six-component
starting state and minimizes the frequency residuals. The assumed carrier
frequency is passed as a fixed argument; it is not one of the fitted
parameters. The optimizer returns an estimated initial state, from which
`state_to_elements` calculates only the semi-major axis and inclination.
These are compared with the same two quantities computed from the synthetic
input state. The code does not calculate all six classical orbital elements.

Because synthetic observations and predictions share the same approximate
propagator, the fit is a demonstration of optimization against a self-
generated model. Any apparent agreement is not evidence that the propagation
is physically accurate or that the fit recovers Sputnik 1's orbit. The
initial-state comments and printed “True” values refer only to this
simulation.

The plot labels also overstate what the program does: “Station Transcriptions”
are generated noisy samples, and “UNIVAC Reconstructed Path” is the output of
SciPy's `least_squares` on the current machine, not a historical UNIVAC result.
The curve plots add the model residual (`predicted - observed`) back to each
observation, which yields the model-predicted frequencies. Treat these labels
as remnants of the exploratory example, not descriptions of the data source.

## Notes

- William H. Guier and George C. Weiffenbach, [“Theoretical Analysis of
  Doppler Radio Signals from Earth Satellites,”](https://doi.org/10.1038/1811525a0)
  *Nature* 181, no. 4622 (1958), 1525–1526.
- William H. Guier and George C. Weiffenbach, [“A Satellite Doppler
  Navigation System,”](https://doi.org/10.1109/JRPROC.1960.287399)
  *Proceedings of the IRE* 48, no. 4 (1960), 507–516.
- Guier, William H., and George C. Weiffenbach. “Genesis of Satellite Navigation.”
  Johns Hopkins APL Technical Digest 18, no. 2 (1997): 178–181.
  Reprinted in Johns Hopkins APL Technical Digest 19, no. 1 (1998): 14–17.
