# SPDX-License-Identifier: GPL-3.0-or-later

from dataclasses import dataclass
from math import pi, cos, sqrt
from typing import Any, ClassVar, override

from ..core import SketchObject, Point2, point2
from .base import ChordLineIndices, ChordLineSectionFeature, ChordLineSectionGeometry


@dataclass
class AppProperty:
    property_type: str
    name: str
    group: str
    value: Any

    def apply(self, sk: SketchObject) -> None:
        sk.addProperty(self.property_type, self.name, self.group)
        setattr(sk, self.name, self.value)


class NACA4SectionGeometry(ChordLineSectionGeometry):
    def __init__(self, sk: SketchObject, i: ChordLineIndices) -> None:
        super().__init__(sk, i)
        self._m: float = 0.02
        self._p: float = 0.40
        self._t: float = 0.12
        self._n: int = 20

    def _read_parameters(self, sk: SketchObject) -> None:
        self._m = sk.MaxCamber
        self._p = sk.MaxCamberPosition
        self._t = sk.Thickness
        self._n = sk.N

    def _norm_yt(self, x_norm: float):
        coef = [0.2969, -0.126, -0.3516, 0.2843, -0.1015]
        powers = [0.5, 1.0, 2.0, 3.0, 4.0]
        f = sum(c * x_norm**p for c, p in zip(coef, powers))
        return f * self._t * 5

    def _norm_yc(self, x_norm: float) -> float:
        p = self._p
        m = self._m
        if x_norm <= p:
            return (m/p**2) * (2*p*x_norm - x_norm**2)
        else:
            return (m/(1-p)**2) * ((1-2*p) + 2*p*x_norm - x_norm**2)

    def _norm_dyc(self, x_norm: float) -> float:
        p = self._p
        m = self._m
        if x_norm <= p:
            return (2*m/p**2) * (p-x_norm)
        else:
            return (2*m/(1-p)**2) * (p - x_norm)

    def _norm_xu(self, x_norm: float) -> float:
        d = self._norm_dyc(x_norm)
        st = d/sqrt(1 + d**2)
        return x_norm - st * self._norm_yt(x_norm)

    def _norm_xl(self, x_norm: float) -> float:
        d = self._norm_dyc(x_norm)
        st = d/sqrt(1 + d**2)
        return x_norm + st * self._norm_yt(x_norm)

    def _norm_yu(self, x_norm: float) -> float:
        d = self._norm_dyc(x_norm)
        ct = 1/sqrt(1 + d**2)
        return self._norm_yc(x_norm) + ct * self._norm_yt(x_norm)

    def _norm_yl(self, x_norm: float) -> float:
        d = self._norm_dyc(x_norm)
        ct = 1/sqrt(1 + d**2)
        return self._norm_yc(x_norm) - ct * self._norm_yt(x_norm)

    def _norm_pu(self, x_norm: float) -> Point2[float]:
        return point2(self._norm_xu(x_norm), self._norm_yu(x_norm))

    def _norm_pl(self, x_norm: float) -> Point2[float]:
        return point2(self._norm_xl(x_norm), self._norm_yl(x_norm))

    @override
    def _normalized_points(self, sk: SketchObject) -> list[Point2[float]]:
        self._read_parameters(sk)
        cs = lambda x: (1-cos(x*pi))/2
        x_norm = list(cs(n/self._n) for n in range(0, self._n + 1))
        x_norm_upper = reversed(x_norm)
        x_norm_lower = iter(x_norm[1:])
        p_upper = list(self._norm_pu(x) for x in x_norm_upper)
        p_lower = list(self._norm_pl(x) for x in x_norm_lower)
        return p_upper + p_lower


class NACA4SectionFeature(ChordLineSectionFeature):
    _properties: ClassVar[list[AppProperty]] = [
        AppProperty('App::PropertyFloat', 'MaxCamber', 'Section', 0.02),
        AppProperty('App::PropertyFloat', 'MaxCamberPosition', 'Section', 0.40),
        AppProperty('App::PropertyFloat', 'Thickness', 'Section', 0.12),
        AppProperty('App::PropertyInteger', 'N', 'Section', 40),
    ]

    def __init__(self, sk: SketchObject):
        super().__init__(sk)
        for p in NACA4SectionFeature._properties:
            p.apply(sk)

    @classmethod
    def _chord_line_geometry_class(cls) -> type[ChordLineSectionGeometry]:
        return NACA4SectionGeometry
