# SPDX-License-Identifier: GPL-3.0-or-later

from abc import ABC, abstractmethod
from collections.abc import Iterable
from typing import overload
import re
from .exprs import ecos, esin

import FreeCAD as App


type Point2Type[T] = 'Point2[T]'
type Transform2Type[T] = 'Transform2[T]'


class Point2[T]:
    def __init__(self, x: T, y: T) -> None:
        self.x: T = x
        self.y: T = y
    
    def __iter__(self) -> Iterable[T]:
        return iter((self.x, self.y))
    
    def __eq__(self, other) -> bool:
        ox, oy = other
        return (self.x == ox) and (self.y == oy)
    
    def __mul__(self, other: T) -> Point2Type[T]:
        return Point2[T](self.x * other, self.y * other)
    
    def __rmul__(self, other: T) -> Point2Type[T]:
        return Point2[T](other * self.x, other * self.y)
    
    def __add__(self, other: Point2Type[T]) -> Point2Type[T]:
        return Point2[T](self.x + other.x, self.y + other.y)
    
    def __sub__(self, other: Point2Type[T]) -> Point2Type[T]:
        return Point2[T](self.x - other.x, self.y - other.y)


def point2[T](x: T, y: T) -> Point2[T]:
    return Point2[T](x, y)


_digits_a_patt = r'((\-)?\d+(\.\d*)?)'
_digits_b_patt = r'((\-)?\.\d+)'
_float_patt = fr'({_digits_a_patt}|{_digits_b_patt})'
_p2_patt = fr'\s*{_float_patt}\s+{_float_patt}\s*'


def parse_point2(line: str) -> Point2[float]:
    args = map(float, re.split(r'\s+', line.strip()))
    return Point2[float](*args)


def parse_point2_list(lines: list[str]) -> list[Point2[float]]:
    def ck(line: str) -> bool:
        return re.fullmatch(_p2_patt, line) is not None
    return [parse_point2(l) for l in filter(ck, lines)]


class Transform2[T](ABC):
    def __init__(self) -> None:
        self._next = None

    @overload
    def __matmul__(self, other: Point2[T]) -> Point2[T]: ...

    @overload
    def __matmul__(self, other: Transform2Type[T]) -> Transform2Type[T]: ...

    def __matmul__(self, other):
        if isinstance(other, Transform2):
            other._next = self
            return other
        elif isinstance(other, Point2):
            p = self._apply(other)
            if self._next is not None:
                return self._next @ p
            return p
        raise RuntimeError
    
    @abstractmethod
    def _apply(self, p: Point2[T]) -> Point2[T]:
        raise NotImplementedError


class Move2[T](Transform2[T]):
    def __init__(self, m: Point2[T]):
        super().__init__()
        self.m = m
    
    def _apply(self, p: Point2[T]) -> Point2[T]:
        return p + self.m


def move2[T](m: Point2[T]) -> Move2[T]:
    return Move2[T](m)


class Rot2[T](Transform2[T]):
    def __init__(self, a: T):
        super().__init__()
        self.ct: T = ecos(a)
        self.st: T = esin(a)
    
    def _apply(self, p: Point2[T]) -> Point2[T]:
        x = p.x * self.ct - p.y * self.st
        y = p.x * self.st + p.y * self.ct
        return Point2[T](x, y)


def rot2[T](a: T) -> Rot2[T]:
    return Rot2[T](a)


class Scale2[T](Transform2[T]):
    def __init__(self, s: T) -> None:
        super().__init__()
        self.s = s
    
    def _apply(self, p: Point2[T]):
        return self.s * p


def scale2[T](s: T) -> Scale2[T]:
    return Scale2[T](s)


i_vec = App.Vector(1.0, 0.0, 0.0)
j_vec = App.Vector(0.0, 1.0, 0.0)
k_vec = App.Vector(0.0, 0.0, 1.0)


def to_vector(
    p: Point2[float],
    i: App.Vector = i_vec,
    j: App.Vector = j_vec) -> App.Vector:
    return p.x * i + p.y * j


def from_vector(v: App.Vector) -> Point2[float]:
    return point2(v.x, v.y)
