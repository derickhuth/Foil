# SPDX-License-Identifier: GPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Any, ClassVar, Iterator, cast, override

import FreeCAD as App
import FreeCADGui as Gui
import Part
import Sketcher

from ..core import BodyObject, SketchObject, Point2, point2, \
    DrawFaceFunc, draw_polyline_face, draw_bspline_face, \
    move2, rot2, scale2


def _find_child(obj, prefix: str) -> App.DocumentObject | None:
    found = list(filter(lambda p: p.Name.startswith(prefix), obj.OutList))
    if len(found) > 0:
        return found[0]
    return None


class ChordLineIndices(object):
    def __init__(self, cli: int, clc: int, aac: int) -> None:
        self._cli = cli
        self._clc = clc
        self._aac = aac

    @property
    def chord_line_index(self) -> int:
        return self._cli

    @property
    def chord_length_constraint_index(self) -> int:
        return self._clc

    @property
    def angle_of_attack_constraint_index(self) -> int:
        return self._aac

    def __iter__(self) -> Iterator[int]:
        return iter((self._cli, self._clc, self._aac))


def _sketch_chord_line(sk: SketchObject) -> ChordLineIndices:
    v0 = App.Vector(10, 0, 0)
    v1 = App.Vector(90, 0, 0)
    cdl_index = sk.addGeometry(Part.LineSegment(v0, v1))
    sk.toggleConstruction(cdl_index)

    cdl_con = Sketcher.Constraint('Distance', cdl_index, 1,  cdl_index, 2, 90)
    cdl_con.Name = "ChordLength"
    cdl_con_index = sk.addConstraint(cdl_con)
    sk.toggleDriving(cdl_con_index)

    aoa_con = Sketcher.Constraint('Angle', cdl_index, 0, -1, 0, 0)
    aoa_con.Name = "AngleOfAttack"
    aoa_con_index = sk.addConstraint(aoa_con)
    sk.toggleDriving(aoa_con_index)

    return ChordLineIndices(cdl_index, cdl_con_index, aoa_con_index)


type SectionFeatureType = 'SectionFeature'
type SectionViewProviderType = 'SectionViewProvider'


class SectionGeometry(ABC):
    @abstractmethod
    def draw(self, sk: SketchObject, df: DrawFaceFunc) -> None:
        ...


class SectionFeature(ABC):
    _draw_styles: ClassVar[dict[str, DrawFaceFunc]] = {
        'Polyline': draw_polyline_face,
        'B-Spline': draw_bspline_face,
    }
    _default_draw_style: ClassVar[str] = 'B-Spline'

    def __init__(self, sk: SketchObject) -> None:
        super().__init__()
        sk.addProperty('App::PropertyEnumeration','DrawStyle', 'Section')
        sk.DrawStyle = list(SectionFeature._draw_styles)
        sk.DrawStyle = SectionFeature._default_draw_style
        sk.Proxy = self

    def execute(self, sk: SketchObject) -> None:
        geom = self.geometry(sk)
        geom.draw(sk, SectionFeature._draw_styles[sk.DrawStyle])

    @abstractmethod
    def geometry(self, sk: SketchObject) -> SectionGeometry:
        ...

    @classmethod
    def name(cls) -> str | None:
        return 'Section'

    @classmethod
    def view_provider(cls, vobj: Gui.ViewProviderDocumentObject)\
            -> SectionViewProviderType:
        return SectionViewProvider(vobj)

    @classmethod
    def create(cls, name: str | None, doc: App.Document,
            parent: BodyObject) -> SectionFeatureType:
        assert parent.TypeId == 'PartDesign::Body'
        sk: SketchObject = cast(SketchObject, doc.addObject(
            'Sketcher::SketchObjectPython',
            name or cls.name() or 'Section'))
        sec = cls(sk)
        parent.addObject(sk)

        yz_plane = _find_child(parent.Origin, 'YZ_Plane')
        assert yz_plane is not None
        sk.AttachmentSupport = [(parent.Origin, (yz_plane.Name or '' + '.',))]
        sk.MapMode = 'FlatFace'
        sk.MapReversed = False
        sk.positionBySupport()

        if App.GuiUp & hasattr(sk, 'ViewObject'):
            cls.view_provider(getattr(sk, 'ViewObject'))

        # TODO: any initialization of section object
        sk.touch()
        doc.recompute()
        return sec


# -noinspection method-may-be-static,unused-parameter
class SectionViewProvider(object):
    def __init__(self, vobj: Gui.ViewProviderDocumentObject) -> None:
        super().__init__()
        # noinspection unresolved-references
        vobj.Proxy = self

    def updateData(self, sk: SketchObject, prop: str) -> None:
        pass

    # noinspection method-may-be-static, unused-parameter
    def getDisplayModes(self, sk: SketchObject) -> list[str]:
        return ['Wireframe', 'Hidden Line', 'No Shading', 'Shaded', 'Flat Lines']

    # noinspection method-may-be-static
    def getDefaultDisplayMode(self) -> str:
        return 'Flat Line'

    # noinspection method-may-be-static
    def setDisplayMode(self, mode: str) -> str:
        return mode

    def dumps(self):
        pass

    def loads(self, state) -> None:
        pass


def _type_as_vector(x: Any) -> App.Vector:
    return cast(App.Vector, x)


class ChordLineSectionGeometry(SectionGeometry, ABC):
    # noinspection unused-parameter
    def __init__(self, sk: SketchObject, i: ChordLineIndices) -> None:
        self._chord_line_indices = i
        super().__init__()

    def origin(self, sk: SketchObject) -> Point2[float]:
        v_origin = _type_as_vector(cast(Part.LineSegment,
            sk.Geometry[self._chord_line_indices.chord_line_index]).StartPoint)
        x, y = v_origin.x, v_origin.y
        return point2(x, y)

    def chord_length(self, sk: SketchObject) -> float:
        return (sk.Constraints[self._chord_line_indices.chord_length_constraint_index]
                .Value)

    def angle_of_attack(self, sk: SketchObject) -> float:
        return (sk.Constraints[self._chord_line_indices
                .angle_of_attack_constraint_index]).Value

    @abstractmethod
    def _normalized_points(self, sk: SketchObject) -> list[Point2[float]]:
        ...

    @override
    def draw(self, sk: SketchObject, df: DrawFaceFunc) -> None:
        tform = (move2(self.origin(sk)) @
                 rot2(-self.angle_of_attack(sk)) @
                 scale2(self.chord_length(sk)))
        pts = [tform @ p for p in self._normalized_points(sk)]
        sk.Shape = df(pts)


class ChordLineSectionFeature(SectionFeature, ABC):
    def __init__(self, sk: SketchObject) -> None:
        super().__init__(sk)
        self._chord_line_indices = _sketch_chord_line(sk)

    @property
    def chord_line_index(self) -> int:
        return self._chord_line_indices.chord_line_index

    def chord_line(self, sk: SketchObject) -> Part.LineSegment:
        return cast(Part.LineSegment, sk.Geometry[self.chord_line_index])

    @property
    def chord_length_constraint_index(self) -> int:
        return self._chord_line_indices.chord_length_constraint_index

    def chord_length_constraint(self, sk: SketchObject) -> Sketcher.Constraint:
        return sk.Constraints[self.chord_length_constraint_index]

    def chord_length(self, sk: SketchObject) -> float:
        return self.chord_length_constraint(sk).Value

    @property
    def angle_of_attack_constraint_index(self) -> int:
        return self._chord_line_indices.angle_of_attack_constraint_index

    def angle_of_attack_constraint(self, sk: SketchObject) -> Sketcher.Constraint:
        return sk.Constraints[self.angle_of_attack_constraint_index]

    def angle_of_attack(self, sk: SketchObject) -> float:
        return self.angle_of_attack_constraint(sk).Value

    @classmethod
    @abstractmethod
    def _chord_line_geometry_class(cls) -> type[ChordLineSectionGeometry]:
        ...

    @override
    def geometry(self, sk: SketchObject) -> SectionGeometry:
        cls = type(self)._chord_line_geometry_class()
        return cls(sk, self._chord_line_indices)

    def dumps(self) -> Any:
        cl, cc, ac = self._chord_line_indices
        return {
            'cli': (cl, cc, ac)
        }

    def loads(self, state: dict[str, Any]) -> None:
        self._chord_line_indices = ChordLineIndices(*state['cli'])
