# SPDX-License-Identifier: GPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import overload, override
import math

type ExprType = 'Expr'
type ExprValue = float | int | bool
type ExprInput = str | ExprValue | ExprType


class Expr(ABC):
    def __init__(self) -> None:
        pass
    
    def __add__(self, rhs: ExprInput) -> ExprType:
        return bexpr('+', self, expr(rhs))

    def __sub__(self, rhs: ExprInput) -> ExprType:
        return bexpr('-', self, expr(rhs))

    def __mul__(self, rhs: ExprInput) -> ExprType:
        return bexpr('*', self, expr(rhs))

    def __truediv__(self, rhs: ExprInput) -> ExprType:
        return bexpr('/', self, expr(rhs))

    def __pow__(self, rhs: ExprInput) -> ExprType:
        return bexpr('^', self, expr(rhs))

    def __lt__(self, rhs: ExprInput) -> ExprType:
        return bexpr('<', self, expr(rhs))

    def __le__(self, rhs: ExprInput) -> ExprType:
        return bexpr('<=', self, expr(rhs))

    def __gt__(self, rhs: ExprInput) -> ExprType:
        return bexpr('>', self, expr(rhs))

    def __ge__(self, rhs: ExprInput) -> ExprType:
        return bexpr('>=', self, expr(rhs))

    def __radd__(self, lhs: ExprInput) -> ExprType:
        return bexpr('+', expr(lhs), self)

    def __rsub__(self, lhs: ExprInput) -> ExprType:
        return bexpr('-', expr(lhs), self)

    def __rmul__(self, lhs: ExprInput) -> ExprType:
        return bexpr('*', expr(lhs), self)

    def __rtruediv__(self, lhs: ExprInput) -> ExprType:
        return bexpr('/', expr(lhs), self)

    def __rpow__(self, lhs: ExprInput) -> ExprType:
        return bexpr('^', expr(lhs), self)

    @abstractmethod
    def __str__(self) -> str:
        ...

    @abstractmethod
    def py_expr_str(self) -> str:
        ...


class AtomExpr(Expr):
    def __init__(self, value: ExprValue | str) -> None:
        super().__init__()
        self._value: ExprValue | str = value

    @override
    def __str__(self) -> str:
        return str(self._value)

    @override
    def py_expr_str(self) -> str:
        return str(self._value)


class BinaryExpr(Expr):
    def __init__(self, op: str, lhs: Expr, rhs: Expr) -> None:
        super().__init__()
        self._op = op
        self._lhs = lhs
        self._rhs = rhs

    @override
    def __str__(self) -> str:
        return f"({self._lhs} {self._op} {self._rhs})"

    @override
    def py_expr_str(self) -> str:
        l_expr = self._lhs.py_expr_str()
        r_expr = self._rhs.py_expr_str()
        if self._op == '^':
            return f"({l_expr} ** {r_expr})"
        return f"({l_expr} {self._op} {r_expr})"


class CondExpr(Expr):
    def __init__(self, cond: Expr, t_expr: Expr, f_expr: Expr):
        super().__init__()
        self._cond = cond
        self._t_expr = t_expr
        self._f_expr = f_expr

    @override
    def __str__(self) -> str:
        return f"({self._cond} ? {self._t_expr} : {self._f_expr})"

    @override
    def py_expr_str(self) -> str:
        c = self._cond.py_expr_str()
        t = self._t_expr.py_expr_str()
        f = self._f_expr.py_expr_str()
        return f"({t} if {c} else {f})"


class FuncExpr(Expr):
    def __init__(self, func: str, args: list[ExprInput]):
        super().__init__()
        self._func = func
        self._args = [expr(a) for a in args]

    @override
    def __str__(self) -> str:
        astr = ', '.join(str(e) for e in self._args)
        return f"{self._func}({astr})"

    @override
    def py_expr_str(self) -> str:
        astr = ', '.join(e.py_expr_str() for e in self._args)
        return f"{self._func}({astr})"


def expr(v: ExprInput) -> Expr:
    if isinstance(v, Expr):
        return v
    return AtomExpr(v)


bexpr = BinaryExpr
cexpr = CondExpr
fexpr = FuncExpr

@overload
def esqrt(e: float | int) -> float: ...
@overload
def esqrt(e: Expr) -> Expr: ...


def esqrt(e: float | int | Expr):
    if isinstance(e, Expr):
        return fexpr('sqrt', [e])
    return math.sqrt(e)


@overload
def esin(e: float | int) -> float: ...
@overload
def esin(e: Expr) -> Expr: ...


def esin(e: float | int | Expr):
    if isinstance(e, Expr):
        return fexpr('sin', [e])
    return math.sin(e)


@overload
def ecos(e: float | int) -> float: ...
@overload
def ecos(e: Expr) -> Expr: ...


def ecos(e: float | int | Expr):
    if isinstance(e, Expr):
        return fexpr('cos', [e])
    return math.cos(e)


def property_expr(obj, prop: str) -> Expr:
    return expr(f"{obj.Name}.{prop}")

