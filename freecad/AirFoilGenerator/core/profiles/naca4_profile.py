# SPDX-License-Identifier: GPL-3.0-or-later

from typing import override

from ..geom import Point2
from .rib_profile_base import RibProfileBase


class NACA4Profile(RibProfileBase):
    def __init__(self,
            cl: float,
            aa: float,
            p0: Point2[float],
            nm: float,
            np: float,
            nt: float,
            pc: int) -> None:
        super().__init__(cl, aa, p0)
        self._m: float = nm
        self._p: float = np
        self._t: float = nt
        self._pc: int = pc

    @property
    def _norm_max_camber(self) -> float:
        return self._m

    @property
    def _norm_max_camber_position(self) -> float:
        return self._p

    @property
    def _norm_thickness(self) -> float:
        return self._t

    @property
    def _point_count(self) -> int:
        return self._pc

    @override
    def _normalized_points(self) -> list[Point2[float]]:
        ...
