"""Test sonucu kaydı ve JSON defteri. Çalıştırılmayan test asla 'gecti' olamaz."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

PASS, FAIL, SKIP = "gecti", "kaldi", "atlandi"
STATUSES = (PASS, FAIL, SKIP)


@dataclass
class TestResult:
    id: str
    group: str
    name: str
    command: str
    expected: str
    actual: str = ""
    status: str = SKIP
    model: str = ""
    metrics: dict = field(default_factory=dict)
    executed: bool = False  # gerçekten çalıştı mı (atlandi ise False)
    duration_s: float = 0.0
    note: str = ""

    def __post_init__(self):
        if self.status not in STATUSES:
            raise ValueError(f"geçersiz durum: {self.status}")

    def validate(self):
        if self.status == PASS and not self.executed:
            raise ValueError(f"{self.id}: çalıştırılmamış test 'gecti' olamaz")
        if self.status == SKIP and not (self.actual or self.note):
            raise ValueError(f"{self.id}: atlanan testin nedeni yazılmalı")


class Ledger:
    """Bir koşunun sonuçları + ortam bilgisi. JSON'a yazılır, rapor üreticisi okur."""

    def __init__(self, path: Path, environment: dict | None = None, run_meta: dict | None = None):
        self.path = Path(path)
        self.environment = environment or {}
        self.run_meta = run_meta or {}
        self.results: list[TestResult] = []
        self.started = time.time()

    def add(self, r: TestResult) -> TestResult:
        r.validate()
        self.results.append(r)
        self.save()
        return r

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "schema": "dronev-e2e/1",
            "run": self.run_meta,
            "environment": self.environment,
            "started_unix": self.started,
            "results": [asdict(r) for r in self.results],
        }
        tmp = self.path.with_suffix(".tmp")
        from .env_info import _mask  # gizlilik: ev klasörü ve IP'ler (127.0.0.1 hariç) maskelenir

        tmp.write_text(_mask(json.dumps(data, indent=2, ensure_ascii=False, default=str)))
        tmp.replace(self.path)


def load(path: Path) -> dict:
    data = json.loads(Path(path).read_text())
    for r in data.get("results", []):
        TestResult(**r).validate()
    return data
