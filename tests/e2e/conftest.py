import sys
from pathlib import Path

# dronev_e2e çekirdek paketin parçası değildir (ROS 2 bağımlılığı ayrı tutulur); testler yoldan yükler.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "e2e"))
