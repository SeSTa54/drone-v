import shutil

import pytest

from dronev import yollar
from dronev.sema import Katalog, build_oku


@pytest.fixture(scope="session")
def katalog():
    return Katalog.yukle(yollar.VERI)


@pytest.fixture(scope="session")
def f450(katalog):
    return katalog.coz(build_oku(yollar.VERI / "ornekler" / "f450_3s.json"))


def pytest_collection_modifyitems(config, items):
    gz_yok = shutil.which("gz") is None
    sitl_yok = shutil.which("sim_vehicle.py") is None
    for item in items:
        if "gazebo" in item.keywords and gz_yok:
            item.add_marker(pytest.mark.skip(reason="Gazebo Harmonic kurulu değil (ATLANDI, geçti sayılmaz)"))
        if "sitl" in item.keywords and sitl_yok:
            item.add_marker(pytest.mark.skip(reason="ArduPilot SITL kurulu değil (ATLANDI, geçti sayılmaz)"))


@pytest.fixture(scope="session")
def f450_ap(katalog):
    return katalog.coz(build_oku(yollar.VERI / "ornekler" / "f450_3s_ardupilot.json"))
