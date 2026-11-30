"""Public API of the vMAR.EQUDIF C23 native binding, EQ-F3."""

from ._native import NativeLibrary, LibraryNotFoundError, AbiMismatchError, EqudifError
from ._api import Problem, FormalProblem, Trajectory, State, EULER_EXPLICIT, RK4_CLASSICAL
from .applied import AppliedCase, AppliedState, AppliedRun, analytic_damped, simulate_case

__all__ = [
    "NativeLibrary", "LibraryNotFoundError", "AbiMismatchError", "EqudifError",
    "Problem", "FormalProblem", "Trajectory", "State",
    "EULER_EXPLICIT", "RK4_CLASSICAL",
    "AppliedCase", "AppliedState", "AppliedRun", "analytic_damped", "simulate_case",
]
