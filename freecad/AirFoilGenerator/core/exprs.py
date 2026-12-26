# SPDX-License-Identifier: GPL-3.0-or-later

from abc import ABC, abstractmethod
import math


class Expr(ABC):
    def __init__(self) -> None:
        pass
    
    def __add__(self, rhs): return bexpr('+', self, expr(rhs))
    def __sub__(self, rhs): return bexpr('-', self, expr(rhs))
    def __mul__(self, rhs): return bexpr('*', self, expr(rhs))
    def __truediv__(self, rhs): return bexpr('/', self, expr(rhs))
    def __pow__(self, rhs): return bexpr('^', self, expr(rhs))
    def __lt__(self, rhs): return bexpr('<', self, expr(rhs))
    def __le__(self, rhs): return bexpr('<=', self, expr(rhs))
    def __gt__(self, rhs): return bexpr('>', self, expr(rhs))
    def __ge__(self, rhs): return bexpr('>=', self, expr(rhs)) 
    def __radd__(self, lhs): return bexpr('+', expr(lhs), self)
    def __rsub__(self, lhs): return bexpr('-', expr(lhs), self)
    def __rmul__(self, lhs): return bexpr('*', expr(lhs), self)
    def __rtruediv__(self, lhs): return bexpr('/', expr(lhs), self)
    def __rpow__(self, lhs): return bexpr('^', expr(lhs), self)

    @abstractmethod
    def __str__(self) -> str:
        pass


class AtomExpr(Expr):
    def __init__(self, value) -> None:
        super().__init__()
        self.value_ = str(value)
    
    def __str__(self) -> str:
        return self.value_


class BinaryExpr(Expr):
    def __init__(self, op, lhs, rhs) -> None:
        super().__init__()
        self.op_ = op
        self.lhs_ = lhs
        self.rhs_ = rhs
    
    def __str__(self) -> str:
        return f"({self.lhs_} {self.op_} {self.rhs_})"


class CondExpr(Expr):
    def __init__(self, cond, t_expr, f_expr):
        super().__init__()
        self.cond_ = cond
        self.t_expr_ = t_expr
        self.f_expr_ = f_expr
    
    def __str__(self) -> str:
        return f"({self.cond_} ? {self.t_expr_} : {self.f_expr_})"


class FuncExpr(Expr):
    def __init__(self, func, args):
        super().__init__()
        self.func_ = func
        self.args_ = [expr(a) for a in args]
    
    def __str__(self) -> str:
        astr = ', '.join(str(e) for e in self.args_)
        return f"{self.func_}({astr})"


def expr(v) -> Expr:
    if isinstance(v, Expr):
        return v
    return AtomExpr(v)


bexpr = BinaryExpr
cexpr = CondExpr
fexpr = FuncExpr


def esqrt(e):
    if isinstance(e, Expr):
        return fexpr('sqrt', [e])
    return math.sqrt(e)


def esin(e):
    if isinstance(e, Expr):
        return fexpr('sin', [e])
    return math.sin(e)


def ecos(e):
    if isinstance(e, Expr):
        return fexpr('cos', [e])
    return math.cos(e)


def property_expr(obj, prop: str) -> Expr:
    return expr(f"{obj.Name}.{prop}")

