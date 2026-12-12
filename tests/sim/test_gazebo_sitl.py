"""Simülasyon testleri (test-ucus ajanı, F1-24..F1-27). Gazebo/SITL yoksa ATLANIR, geçti sayılmaz."""

import subprocess

import pytest

from dronev import yollar
from dronev.fizik import fizik_hesapla
from dronev.sdf import paket_yaz


@pytest.mark.gazebo
def test_gz_sdf_dogrulama(f450, tmp_path):
    hedef = paket_yaz(f450, fizik_hesapla(f450), tmp_path, yollar.SABLONLAR)
    p = subprocess.run(["gz", "sdf", "-k", str(hedef / "model.sdf")], capture_output=True, text=True, check=False)
    assert p.returncode == 0, p.stdout + p.stderr


@pytest.mark.gazebo
@pytest.mark.sitl
def test_sitl_kalkis_hover():
    pytest.skip("F1-26: GUIDED arm → 5 m kalkış → 20 s hover senaryosu Gazebo kurulu ortamda yazılacak")
