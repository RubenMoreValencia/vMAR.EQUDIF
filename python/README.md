# vmar-equdif — C23-backed Python bindings

This is an FFI consumer of the separately compiled native `libvmar_equdif`.
Install with `python -m pip install -e ./python` from the repository root.
Build the native library using `make shared` (macOS: `.dylib`, Linux: `.so`).
Set `VMAR_EQUDIF_LIBRARY_PATH` to its absolute path or leave it unset for
automatic lookup in this checkout. No NumPy, pandas, matplotlib, or R dependency
is required to run the binding. The C23 library is **not** bundled in the wheel.

Since EQ-F4, the standard-library-only `vmar_equdif.applied` module provides
reproducible physical-oscillator examples, energy/work/dissipation observations
and analytic checks. The native C23 library remains the sole numerical
integrator. The optional external vMAR.Differential comparison is an example,
not a package dependency.

An FFI ABI version handshake precedes any C call. All object lifetimes are
explicit and support Python `with` context managers. The mathematical
parser/validator remains in C23, including FormalProblem.v1 inputs.
