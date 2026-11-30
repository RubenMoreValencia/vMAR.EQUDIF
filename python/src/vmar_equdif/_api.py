"""High-level, owning wrappers for vMAR.EQUDIF's native mathematical objects."""

from __future__ import annotations

import ctypes as C
from dataclasses import dataclass
from typing import Any, Mapping

from ._native import NativeLibrary, _FormalV1, _bytes

EULER_EXPLICIT = 1
RK4_CLASSICAL = 2
FAMILIES = {"euler": 1, "order_n": 2, "editable": 3}


@dataclass(frozen=True)
class FormalProblem:
    """FormalProblem.v1: a data contract for any future semantic producer.

    This is **not** a semantic parser. C23 always validates the mathematical
    expressions, initial conditions, and optional registered reference.
    """

    family: str
    x1: float
    equation: str | None = None
    conditions: str | None = None
    a: str | None = None
    b: str | None = None
    c: str | None = None
    g: str | None = None
    reference: str | None = None
    x0: float = 0.0
    y0: float = 0.0
    dy0: float = 0.0
    contract_version: int = 1
    flags: int = 0

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, Any]) -> "FormalProblem":
        """Create typed input from a proposed semantic mapping, without trusting it."""
        return cls(**dict(mapping))


@dataclass(frozen=True)
class State:
    x: float
    values: tuple[float, ...]


class _Owning:
    _release_name: str

    def __init__(self, engine: NativeLibrary, handle: C.c_void_p):
        self._engine = engine
        self._ptr = handle

    def _get(self) -> C.c_void_p:
        if not self._ptr.value:
            raise RuntimeError("native object already closed")
        return self._ptr

    def close(self) -> None:
        if self._ptr.value:
            fn = getattr(self._engine._dll, self._release_name)
            self._engine._check(fn(C.byref(self._ptr)))

    def __enter__(self):
        self._get()
        return self

    def __exit__(self, *_):
        self.close()

    def __del__(self):
        try:
            self.close()
        except (AttributeError, RuntimeError, OSError):
            pass


class Problem(_Owning):
    _release_name = "vmar_equdif_ffi_problem_release"

    @classmethod
    def euler(cls, engine: NativeLibrary, equation: str, *,
              x0: float, y0: float, x1: float) -> "Problem":
        ptr = C.c_void_p()
        engine._check(engine._dll.vmar_equdif_ffi_problem_euler(
            _bytes(equation), x0, y0, x1, C.byref(ptr)))
        return cls(engine, ptr)

    @classmethod
    def order_n(cls, engine: NativeLibrary, equation: str, conditions: str,
                *, x1: float) -> "Problem":
        ptr = C.c_void_p()
        engine._check(engine._dll.vmar_equdif_ffi_problem_order_n(
            _bytes(equation), _bytes(conditions), x1, C.byref(ptr)))
        return cls(engine, ptr)

    @classmethod
    def editable(cls, engine: NativeLibrary, *, a: str, b: str, c: str,
                 g: str, x0: float, y0: float, dy0: float, x1: float,
                 reference: str | None = None) -> "Problem":
        ptr = C.c_void_p()
        engine._check(engine._dll.vmar_equdif_ffi_problem_editable(
            _bytes(a), _bytes(b), _bytes(c), _bytes(g), x0, y0, dy0, x1,
            _bytes(reference), C.byref(ptr)))
        return cls(engine, ptr)

    @classmethod
    def from_formal(cls, engine: NativeLibrary, formal: FormalProblem) -> "Problem":
        if formal.family not in FAMILIES:
            raise ValueError(f"unsupported FormalProblem.v1 family: {formal.family!r}")
        ir = _FormalV1()
        ir.struct_size = C.sizeof(_FormalV1)
        ir.contract_version = formal.contract_version
        ir.family = FAMILIES[formal.family]
        ir.flags = formal.flags
        ir.x0, ir.y0, ir.dy0, ir.x1 = (formal.x0,formal.y0,formal.dy0,formal.x1)
        for key in ("equation", "conditions", "a", "b", "c", "g", "reference"):
            setattr(ir, key, _bytes(getattr(formal, key)))
        ptr=C.c_void_p()
        engine._check(engine._dll.vmar_equdif_ffi_problem_from_formal_v1(
            C.byref(ir), C.byref(ptr)))
        return cls(engine, ptr)

    def info(self) -> tuple[int, float, float]:
        n, x0, x1 = C.c_uint32(), C.c_double(), C.c_double()
        self._engine._check(self._engine._dll.vmar_equdif_ffi_problem_info(
            self._get(), C.byref(n), C.byref(x0), C.byref(x1)))
        return n.value, x0.value, x1.value

    def initial(self) -> tuple[float, ...]:
        n, _, _ = self.info()
        buf = (C.c_double * n)()
        self._engine._check(self._engine._dll.vmar_equdif_ffi_problem_copy_initial(
            self._get(), buf, n))
        return tuple(buf)

    def integrate(self, *, method: int, steps: int) -> "Trajectory":
        if not isinstance(steps, int) or isinstance(steps, bool) or not 1 <= steps <= 100000:
            raise ValueError("steps must be an integer from 1 through 100000")
        if method not in (EULER_EXPLICIT, RK4_CLASSICAL):
            raise ValueError("method must be EULER_EXPLICIT or RK4_CLASSICAL")
        ptr = C.c_void_p()
        self._engine._check(self._engine._dll.vmar_equdif_ffi_integrate(
            self._get(), method, steps, C.byref(ptr)))
        return Trajectory(self._engine, ptr)


class Trajectory(_Owning):
    _release_name = "vmar_equdif_ffi_trajectory_release"

    def info(self) -> tuple[int, int, int, int]:
        n, steps, field_i, field_r = (C.c_uint32(),C.c_uint64(),C.c_uint64(),C.c_uint64())
        self._engine._check(self._engine._dll.vmar_equdif_ffi_trajectory_info(
            self._get(), C.byref(n), C.byref(steps),
            C.byref(field_i), C.byref(field_r)))
        return n.value, steps.value, field_i.value, field_r.value

    def state(self, index: int) -> State:
        n, steps, _, _ = self.info()
        if not isinstance(index, int) or not 0 <= index <= steps:
            raise IndexError(index)
        x = C.c_double()
        buf = (C.c_double * n)()
        self._engine._check(self._engine._dll.vmar_equdif_ffi_trajectory_copy_state(
            self._get(), index, C.byref(x), buf, n))
        return State(x.value, tuple(buf))

    def states(self) -> list[State]:
        _, steps, _, _ = self.info()
        return [self.state(k) for k in range(steps+1)]
