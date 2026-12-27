# SPDX-License-Identifier: GPL-3.0-or-later

import importlib.resources

import os
import os.path
from urllib.request import urlopen
from typing import ClassVar

from ..core import Point2, parse_point2_list

import FreeCAD as App

try:
    from importlib.resources.abc import Traversable
except ImportError:
    from importlib.abc import Traversable


class Resources:
    """Addon AirFoilGenerator resource manager"""

    _pkg: ClassVar[Traversable] = importlib.resources.files(__name__)
    _gui_icons_added: ClassVar[bool] = False
    _gui_translations_added: ClassVar[bool] = False
    _selig_url: ClassVar[str] = "https://m-selig.ae.illinois.edu/ads/coord_seligFmt/"

    @classmethod
    def icon(cls, path: str) -> str:
        """Resolve relative icon path to actual path in the module system"""
        base = cls._pkg / "icons"
        return str(base.joinpath(path))

    @classmethod
    def __truediv__(cls, path: str) -> str:
        """Resolve relative resource path to actual path in the module system"""
        return str(cls._pkg.joinpath(path))

    @classmethod
    def gui_register_icons(cls) -> bool:
        if not App.GuiUp:
            msg = f"{__name__}: Icon path cannot be added without Gui."
            raise RuntimeError(msg)

        if cls._gui_icons_added:
            return False

        icons = str(cls._pkg / "icons")
        App.Gui.addIconPath(icons)
        cls._gui_icons_added = True
        return True

    @classmethod
    def gui_register_translations(cls) -> bool:
        if not App.GuiUp:
            msg = f"{__name__}: Translations path cannot be added without Gui."
            raise RuntimeError(msg)

        if cls._gui_translations_added:
            return False

        translations = str(cls._pkg / "translations")
        App.Console.PrintLog(f"Installing {cls.__qualname__}: translations={translations}\n")
        App.Gui.addLanguagePath(translations)
        App.Gui.updateLocale()
        cls._gui_translations_added = True
        return True
    
    @classmethod
    def selig_profiles(cls) -> list[str]:
        ls_file = str((cls._pkg / "profiles").joinpath( "selig.txt"))
        with open(ls_file, 'r') as f:
            return [line.strip()[:-4] for line in f.readlines()]
    
    @classmethod
    def _selig_profile_path(cls, profile: str) -> str:
        selig_dir = cls._pkg / "profiles" / "selig"
        if not os.path.exists(str(selig_dir)):
            os.makedirs(str(selig_dir))
        return str(selig_dir.joinpath(profile + ".dat"))

    @classmethod
    def _selig_profile_url(cls, profile: str) -> str:
        return cls._selig_url + profile + ".dat"

    @classmethod
    def load_selig_profile(cls, profile: str) -> list[Point2[float]]:
        path = cls._selig_profile_path(profile)
        if not os.path.exists(path):
            with open(path, 'w') as f:
                url_path = cls._selig_profile_url(profile)
                with urlopen(url_path) as r:
                    f.write(r.read())
        with open(path, 'r') as f:
            return parse_point2_list(f.readlines())
