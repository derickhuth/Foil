# SPDX-License-Identifier: GPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import ClassVar, cast, override

import FreeCAD as App
import FreeCADGui as Gui

from ..core import BodyObject
from ..resources import Resources
from ..sections.base import SectionFeature
from ..sections import DataSectionFeature, NACA4SectionFeature


# noinspection method-may-be-static
class SectionCommand(ABC):
    @classmethod
    @abstractmethod
    def _feature_class(cls) -> type[SectionFeature]:
        ...

    @classmethod
    @abstractmethod
    def name(cls) -> str:
        ...

    # noinspection unresolved-references
    def Activated(self) -> None:
        sel = Gui.Selection.getSelection()
        parent = cast(BodyObject, sel[0])
        self._feature_class().create(None, parent.Document, parent)

    # noinspection unresolved-references
    def IsActive(self) -> bool:
        sel = Gui.Selection.getSelection()
        if len(sel) == 1:
            obj = sel[0]
            if obj.TypeId == "PartDesign::Body":
                return True
        return False

    @classmethod
    def Install(cls) -> None:
        if App.GuiUp:
            Gui.addCommand(cls.name(), cls())


# noinspection method-may-be-static
class DataSectionCommand(SectionCommand):
    _name: ClassVar[str] = "AirFoilGenerator_DataSectionCommand"
    
    def GetResources(self) -> dict[str, str]:
        return {
            "Pixmap": Resources.icon("DataSectionCMD.svg"),
            "MenuText": "Data Section",
            "ToolTip": "Generates an airfoil section from a database",
        }

    @classmethod
    @override
    def name(cls) -> str:
        return cls._name

    @classmethod
    @override
    def _feature_class(cls) -> type[DataSectionFeature]:
        return DataSectionFeature


# noinspection method-may-be-static
class NACA4SectionCommand(SectionCommand):
    _name: ClassVar[str] = "AirFoilGenerator_NACA4SectionCommand"

    def GetResources(self) -> dict[str, str]:
        return {
            "Pixmap": Resources.icon("Naca4SectionCMD.svg"),
            "MenuText": "NACA4 Section",
            "ToolTip": "Generates a NACA4 section",
        }

    @classmethod
    @override
    def name(cls) -> str:
        return cls._name

    @classmethod
    @override
    def _feature_class(cls) -> type[NACA4SectionFeature]:
        return NACA4SectionFeature
