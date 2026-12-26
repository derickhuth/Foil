# SPDX-License-Identifier: GPL-3.0-or-later

from typing import ClassVar, override

from ..resources import Resources
from ..core import Point2, SketchObject
from .base import ChordLineIndices, ChordLineSectionFeature, ChordLineSectionGeometry


class DataSectionGeometry(ChordLineSectionGeometry):
    def __init__(self,  sk: SketchObject, i: ChordLineIndices) -> None:
        super().__init__(sk, i)

    @override
    def _normalized_points(self, sk: SketchObject) -> list[Point2[float]]:
        profile: str = sk.Profile
        return Resources.load_selig_local_profile(profile)


class DataSectionFeature(ChordLineSectionFeature):
    _default_profile : ClassVar[str]= 'naca2412'

    def __init__(self, sk: SketchObject) -> None:
        super().__init__(sk)
        profile_list = Resources.selig_profiles()
        sk.addProperty('App::PropertyEnumeration', 'Profile', 'Section')
        sk.Profile = profile_list
        sk.Profile = DataSectionFeature._default_profile

    @override
    @classmethod
    def _chord_line_geometry_class(cls) -> type[ChordLineSectionGeometry]:
        return DataSectionGeometry

