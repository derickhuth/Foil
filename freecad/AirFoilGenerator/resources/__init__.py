# SPDX-License-Identifier: GPL-3.0-or-later

import importlib.resources

import os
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
        App.Console.PrintLog(f"Installing {__name__}: icons={icons}\n")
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
        selig_dir = cls._pkg / "profiles" / "selig"
        def ck(df: str) -> bool:
            return df.endswith(".dat")
        return list(df[:-4] for df in filter(ck, os.listdir(str(selig_dir))))
    
    @classmethod
    def selig_local_profile_path(cls, profile: str) -> str:
        selig_dir = cls._pkg / "profiles" / "selig"
        return str(selig_dir.joinpath(profile + ".dat"))

    @classmethod
    def selig_web_profile_path(cls, profile: str) -> str:
        return cls._selig_url + profile + ".dat"

    @classmethod
    def load_selig_local_profile(cls, profile: str) -> list[Point2[float]]:
        with open(cls.selig_local_profile_path(profile)) as f:
            return parse_point2_list(f.readlines())

    @classmethod
    def load_selig_web_profile(cls, profile: str) -> list[Point2[float]]:
        with urlopen(cls.selig_web_profile_path(profile)) as f:
            return parse_point2_list(f.readlines())

