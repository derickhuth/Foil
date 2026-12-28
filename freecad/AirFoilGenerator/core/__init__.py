# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Any, TypeVar

from .exprs import Expr, AtomExpr, BinaryExpr, CondExpr, FuncExpr, \
    expr, bexpr, cexpr, fexpr, esqrt, ecos, esin, \
    property_expr
from .geom import Point2, Transform2, Move2, Rot2, Scale2, \
    point2, move2, rot2, scale2, to_vector, from_vector, \
    parse_point2_list
from .draw import SketchObject, BodyObject, \
    DrawFaceFunc, draw_polyline_face, draw_bspline_face


_T = TypeVar("_T")


# noinspection unused-parameter
def get_proxy(tp: type[_T], obj: Any) -> _T:
    return obj.Proxy


def set_proxy(obj: Any, proxy: Any) -> None:
    obj.Proxy = proxy

