"""Versioned knowledge-base models and source adapters."""

from .build import KbManifest, KbManifestFile, build_kb_package
from .datatft import normalize_set, parse_season_urls, pick_season_url
from .models import KbAugment, KbChampion, KbComp, KbComps, KbItem, KbSet, KbTrait
from .tftable import derive_set_number, normalize_comps, page_props

__all__ = [
    "KbAugment",
    "KbChampion",
    "KbComp",
    "KbComps",
    "KbItem",
    "KbManifest",
    "KbManifestFile",
    "KbSet",
    "KbTrait",
    "build_kb_package",
    "derive_set_number",
    "normalize_comps",
    "normalize_set",
    "page_props",
    "parse_season_urls",
    "pick_season_url",
]
