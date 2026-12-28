# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Protocol

import FreeCAD as App
import Part
import Sketcher

from .geom import Point2, to_vector, i_vec, j_vec


class DrawFaceFunc(Protocol):
    def __call__(self,
            pts: list[Point2[float]],
            i: App.Vector = i_vec,
            j: App.Vector = j_vec) -> Part.Shape:
        ...


type SketchObject = \
    App.DocumentObject & \
    Sketcher.SketchObject & \
    Part.AttachExtension
type BodyObject = (App.DocumentObject & App.GroupExtension)


def draw_polyline_face(
        pts: list[Point2[float]],
        i: App.Vector = i_vec,
        j: App.Vector = j_vec) -> Part.Shape:
    vl = list(to_vector(p, i, j) for p in pts)
    lns: list[Part.LineSegment] = []
    for i in range(len(vl) - 1):
        v0, v1 = vl[i], vl[i + 1]
        lns.append(Part.LineSegment(v0, v1))
    if pts[0] != pts[-1]:
        v0, v1 = vl[-1], vl[0]
        lns.append(Part.LineSegment(v0, v1))
    return Part.makeFace(Part.Wire([ls.toShape() for ls in lns]), '')


def draw_bspline_face(
        pts: list[Point2[float]],
        i: App.Vector = i_vec,
        j: App.Vector = j_vec) -> Part.Shape:
    vl = list(to_vector(p, i, j) for p in pts)
    bs = Part.BSplineCurve()
    bs.interpolate(vl)
    if pts[0] != pts[-1]:
        v0, v1 = vl[-1], vl[0]
        sl = [bs.toShape(), Part.LineSegment(v0, v1).toShape()]
    else:
        sl = [bs.toShape()]
    return Part.makeFace(Part.Wire(sl), '')
