"""Lisans normalleştirme ve depo/ürün uygunluk kararı (CLAUDE.md: lisansı belirsiz veya ticari kullanıma kapalı
CAD/mesh kullanılmaz)."""

import re
from enum import Enum

from pydantic import BaseModel


class LisansKarari(str, Enum):
    UYGUN = "uygun"            # ticari kullanım + türev serbest (atıf gerekebilir)
    KOSULLU = "kosullu"        # kullanılabilir ama depoya kopyalanmaz / paylaşım koşulu var
    UYGUN_DEGIL = "uygun_degil"
    BELIRSIZ = "belirsiz"      # lisans yok/okunamadı: depoya alınmaz, insan kararı gerekir


class Lisans(BaseModel):
    ham: str | None
    kimlik: str          # normalleştirilmiş kısa ad (SPDX benzeri)
    karar: LisansKarari
    gerekce: str
    atif_gerekir: bool = False


# Sıra önemli: önce kısıtlayıcı ekler (NC/ND), sonra genel CC.
_KURALLAR: list[tuple[str, str, LisansKarari, str, bool]] = [
    (r"grabcad", "grabcad", LisansKarari.UYGUN_DEGIL, "GrabCAD: ticari kullanım tasarımcının açık iznini ister", False),
    (r"\b(nc|non[\s-]?commercial|noncommercial|ticari olmayan)\b|by[-_]nc",
     "cc-by-nc", LisansKarari.UYGUN_DEGIL, "ticari olmayan (NC) lisans", True),
    (r"\b(nd|no[\s-]?deriv\w*|noderivatives)\b|by[-_]nd",
     "cc-by-nd", LisansKarari.UYGUN_DEGIL, "türev yasak (ND): mesh sadeleştirme/dönüştürme türev sayılır", True),
    ((r"standard( digital file)?( license)?$|^st$|sketchfab standard|editorial|^ed$|all rights reserved|"
     r"personal use|kişisel kullanım|proprietary"),
     "kisitli", LisansKarari.UYGUN_DEGIL, "standart/editoryal/kişisel kullanım lisansı", False),
    (r"cc0|public domain|kamu malı|publicdomain|unlicense", "cc0", LisansKarari.UYGUN, "kamu malı / CC0", False),
    (r"by[-_\s]?sa|share[\s-]?alike|attribution[-\s]share", "cc-by-sa", LisansKarari.UYGUN,
     "CC BY-SA: atıf + aynı lisansla paylaşım", True),
    (r"cc[-_\s]?by|creative commons[\s-]+attribution|^by$|attribution( 4\.0| 3\.0)?$", "cc-by",
     LisansKarari.UYGUN, "CC BY: atıf ile serbest", True),
    (r"\bmit\b", "mit", LisansKarari.UYGUN, "MIT", True),
    (r"bsd", "bsd", LisansKarari.UYGUN, "BSD", True),
    (r"apache", "apache-2.0", LisansKarari.UYGUN, "Apache-2.0", True),
    (r"cern[\s-]?ohl[\s-]?(v?2[\s-]?)?s\b|cern-ohl-s", "cern-ohl-s", LisansKarari.KOSULLU,
     "CERN-OHL-S: güçlü paylaşım koşulu, depoya kopyalanmaz, URL ile önbelleğe alınır", True),
    (r"cern[\s-]?ohl", "cern-ohl", LisansKarari.UYGUN, "CERN açık donanım lisansı (atıf)", True),
    (r"\blgpl", "lgpl", LisansKarari.KOSULLU, "LGPL: kopyalanmaz, kaynak+lisans belirtilerek referans", True),
    (r"\bgpl|gnu general", "gpl", LisansKarari.KOSULLU, "GPL: depoya kopyalanmaz (CLAUDE.md), yalnız URL ile", True),
]

_BELIRSIZ = {"", "none", "null", "other", "noassertion", "unknown", "belirsiz", "yok", "n/a", "custom"}


def lisans_coz(ham: str | None) -> Lisans:
    """Serbest metin veya SPDX/slug lisansını karara çevirir. Tanınmayan her şey BELIRSIZ'dir."""
    if ham is None or ham.strip().lower() in _BELIRSIZ:
        return Lisans(ham=ham, kimlik="belirsiz", karar=LisansKarari.BELIRSIZ,
                      gerekce="lisans belirtilmemiş: belirsiz, depoya alınmaz")
    m = ham.strip().lower()
    for desen, kimlik, karar, gerekce, atif in _KURALLAR:
        if re.search(desen, m):
            return Lisans(ham=ham, kimlik=kimlik, karar=karar, gerekce=gerekce, atif_gerekir=atif)
    return Lisans(ham=ham, kimlik="belirsiz", karar=LisansKarari.BELIRSIZ,
                  gerekce=f"tanınmayan lisans '{ham}': belirsiz, depoya alınmaz")
