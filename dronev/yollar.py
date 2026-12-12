"""Depo içi varsayılan yollar (K10: editable kurulum)."""

from pathlib import Path

DEPO_KOKU = Path(__file__).resolve().parent.parent
VERI = DEPO_KOKU / "veri"
SABLONLAR = DEPO_KOKU / "sablonlar"
CIKTILAR = DEPO_KOKU / "ciktilar"
SEMA = DEPO_KOKU / "sema"
