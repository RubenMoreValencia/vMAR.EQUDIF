# Change log — vMAR.EQUDIF

This file summarizes research milestones, not automatic claims of universal mathematical correctness.

## EQ-F4 — 0.4.0.dev1 (publication candidate)

- Added fixed applied oscillator/forcing bank with six scenarios and explicit physical-energy observables.
- Added independent base-R RK4 oracle with complete state, energy, work, dissipation, and reference comparisons.
- Added Python applied-simulation consumer and tests, optional vMAR.Differential comparison, dynamic R plots, and scientific/publication documentation.
- Preserved EQ-F3 ABI 1.0 and the EQ-F2 C23 integrator sources without numerical changes.

## EQ-F3 — FFI ABI 1.0 / Python 0.3.0.dev1 (verified)

- C23 shared and static FFI, ABI handshake, memory ownership, FormalProblem.v1 data contract.
- Python standard-library binding and R–C23/FFI independent parity on 2,513 states across 18 cases.

## EQ-F2 — Native core 0.2 (verified)

- Native Euler, order-n companion-system RK4, and editable second-order RK4.
- Independent R–C23 validation over 18 fixed cases; explicit reporting/integration field costs.

## EQ-F1 — Contracts and independent R oracle (verified)

- Formal contracts, fixed source-specific bank and mathematical references.
