# SPDX-License-Identifier: GPL-3.0-or-later

"""Example FreeCAD Workbench."""

from typing import ClassVar, override

import FreeCAD as App
import FreeCADGui as Gui

# noinspection unresolved-references
translate = App.Qt.translate

from .resources import Resources
from .commands import DataSectionCommand, NACA4SectionCommand


class AirFoilGeneratorWorkbench(Gui.Workbench):
    MenuText: ClassVar[str] = "Foil"
    ToolTip: ClassVar[str] = "Foil workbench"
    Icon: ClassVar[object | None] = Resources.icon("AirFoilGenerator-wb.svg")

    @override
    def Initialize(self) -> None:
        commands = [DataSectionCommand.name(), NACA4SectionCommand.name()]
        self.appendToolbar("AirFoilGenerator", commands)
        self.appendMenu("AirFoilGenerator", commands)

    def Activated(self) -> None:
        pass

    def Deactivated(self) -> None:
        pass

    @override
    def ContextMenu(self, recipient: object) -> None:
        self.appendContextMenu("", [
            DataSectionCommand.name(),
            NACA4SectionCommand.name()])

    @classmethod
    def Install(cls) -> None:
        Gui.addWorkbench(cls)
