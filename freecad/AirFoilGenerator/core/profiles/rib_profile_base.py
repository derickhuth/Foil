# SPDX-License-Identifier: GPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import ClassVar

import Part

from ..geom import Point2, move2, rot2, scale2, k_vec
from ..draw import DrawFaceFunc, draw_bspline_face, draw_polyline_face


class RibProfileBase(ABC):
    _draw_styles: ClassVar[dict[str, DrawFaceFunc]] ={
        "Polyline": draw_polyline_face,
        "B-Spline": draw_bspline_face,
    }

    def __init__(self, cl: float, aa: float, p0: Point2[float]) -> None:
        self._cl: float = cl
        self._aa: float = aa
        self._p0: Point2[float] = p0

    @property
    def _chord_length(self) -> float:
        return self._cl

    @property
    def _angle_of_attack(self) -> float:
        return self._aa

    @property
    def _origin(self) -> Point2[float]:
        return self._p0

    @abstractmethod
    def _normalized_points(self) -> list[Point2[float]]:
        ...

    @classmethod
    def draw_style_names(cls) -> list[str]:
        return list(cls._draw_styles.keys())

    def draw_2d_shape(self, draw_style: str) -> Part.Shape:
        fn = type(self)._draw_styles[draw_style]
        tform = (move2(self._origin) @
                 rot2(-self._angle_of_attack) @
                 scale2(self._chord_length))
        pl = list(tform @ p for p in self._normalized_points())
        return fn(pl)

    def draw_3d_shape(self, draw_style: str, width: float) -> Part.Shape:
        s = self.draw_2d_shape(draw_style)
        return s.extrude(width * k_vec)
