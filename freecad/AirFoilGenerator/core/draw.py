# SPDX-License-Identifier: GPL-3.0-or-later

from collections.abc import Callable
from typing import Protocol

import FreeCAD as App
import Part
import Sketcher

from .geom import Point2, to_vector


class HasShapeFuncs(Protocol):
    def _get_Shape(self) -> Part.Shape: ...
    def _set_Shape(self, shape: Part.Shape) -> None: ...
    Shape = property(_get_Shape, _set_Shape)


type DrawFaceFunc = Callable[[list[Point2[float]]], Part.Shape]
type SketchObject = \
    App.DocumentObject & \
    Sketcher.SketchObject & \
    Part.AttachExtension
type BodyObject = (App.DocumentObject & App.GroupExtension)


def draw_polyline_face(pts: list[Point2[float]]) -> Part.Shape:
    vt = list(map(to_vector, pts))
    lns: list[Part.LineSegment] = []
    for i in range(len(vt) - 1):
        v0, v1 = vt[i], vt[i + 1]
        lns.append(Part.LineSegment(v0, v1))
    if pts[0] != pts[-1]:
        v0, v1 = vt[-1], vt[0]
        lns.append(Part.LineSegment(v0, v1))
    return Part.makeFace(Part.Wire([ls.toShape() for ls in lns]), '')


def draw_bspline_face(pts: list[Point2[float]]) -> Part.Shape:
    vl = list(map(to_vector, pts))
    bs = Part.BSplineCurve()
    bs.interpolate(vl)
    if pts[0] != pts[-1]:
        v0, v1 = vl[-1], vl[0]
        sl = [bs.toShape(), Part.LineSegment(v0, v1).toShape()]
    else:
        sl = [bs.toShape()]
    return Part.makeFace(Part.Wire(sl), '')