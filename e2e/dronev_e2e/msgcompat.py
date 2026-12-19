"""px4_msgs <-> PX4 mesaj tanımı uyumluluğu ve beklenen DDS topic adları (ROS 2 gerektirmez).

PX4 v1.16+ mesaj sürümlemesi: `msg/versioned/*.msg` içindeki `MESSAGE_VERSION` > 0 ise uXRCE-DDS
istemcisi topic adına `_v<N>` ekler (src/modules/uxrce_dds_client/utilities.hpp,
generate_topic_name). px4_msgs eski sürümdeyse topic adı tutmaz ve veri hiç gelmez; alan düzeni farklı
ama sürüm aynıysa veri gelir ama yanlış çözülür. Bu yüzden iki kontrol yapılır: sürüm sabiti ve alan
imzası (yorum/boşluk/sabitler hariç tip+ad dizisi). Yalnızca sabit farkı wire formatını değiştirmez.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

_FIELD = re.compile(r"^([A-Za-z0-9_/]+(?:\[[0-9<=]*\])?)\s+([A-Za-z0-9_]+)\s*(?:=\s*(.+))?$")


@dataclass
class MsgDef:
    name: str
    fields: list[tuple[str, str]] = field(default_factory=list)
    constants: dict[str, str] = field(default_factory=dict)
    path: str = ""

    @property
    def version(self) -> int:
        return int(self.constants.get("MESSAGE_VERSION", "0"))

    @property
    def field_signature(self) -> str:
        txt = ";".join(f"{t} {n}" for t, n in self.fields)
        return hashlib.sha256(txt.encode()).hexdigest()[:16]


def parse_msg(text: str, name: str = "", path: str = "") -> MsgDef:
    m = MsgDef(name=name, path=path)
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        g = _FIELD.match(line)
        if not g:
            continue
        typ, fname, const = g.group(1), g.group(2), g.group(3)
        if const is not None:
            m.constants[fname] = const.strip()
        else:
            m.fields.append((typ, fname))
    return m


def load_dir(*dirs: Path) -> dict[str, MsgDef]:
    """Birden çok klasörden .msg yükler (PX4: msg/ ve msg/versioned/)."""
    out: dict[str, MsgDef] = {}
    for d in dirs:
        d = Path(d)
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.msg")):
            out[p.stem] = parse_msg(p.read_text(encoding="utf-8", errors="replace"), p.stem, str(p))
    return out


def snake_to_camel(s: str) -> str:
    return "".join(part.capitalize() for part in s.split("_"))


def load_dds_topics(yaml_path: Path) -> dict:
    """dds_topics.yaml -> {'publications': [(topic, Type)], 'subscriptions': [...], ...}."""
    import yaml  # ROS 2 Jazzy ile gelir (python3-yaml); çekirdek bağımlılığı değil

    data = yaml.safe_load(Path(yaml_path).read_text())
    out = {}
    for key in ("publications", "subscriptions", "subscriptions_multi"):
        items = data.get(key) or []
        out[key] = [(it["topic"], it["type"].split("::")[-1]) for it in items]
    return out


def load_rate_limits(yaml_path: Path) -> dict[str, float]:
    import yaml

    data = yaml.safe_load(Path(yaml_path).read_text())
    return {it["topic"]: float(it["rate_limit"]) for it in (data.get("publications") or []) if "rate_limit" in it}


def expected_topic(topic: str, type_name: str, px4_defs: dict[str, MsgDef], namespace: str = "") -> str:
    ver = px4_defs[type_name].version if type_name in px4_defs else 0
    base = (f"/{namespace.strip('/')}" if namespace else "") + topic
    return f"{base}_v{ver}" if ver else base


@dataclass
class CompatReport:
    checked: int
    identical: list[str]
    constant_only: list[str]  # alanlar aynı, sabitler farklı (wire uyumlu)
    field_mismatch: list[str]  # alan imzası farklı (wire UYUMSUZ)
    version_mismatch: list[str]  # MESSAGE_VERSION farklı (topic adı tutmaz)
    missing_in_px4_msgs: list[str]
    extra_in_px4_msgs: list[str]
    details: dict

    @property
    def compatible(self) -> bool:
        return not (self.field_mismatch or self.version_mismatch or self.missing_in_px4_msgs)

    def as_dict(self) -> dict:
        return {
            "checked": self.checked,
            "compatible": self.compatible,
            "identical": len(self.identical),
            "constant_only": self.constant_only,
            "field_mismatch": self.field_mismatch,
            "version_mismatch": self.version_mismatch,
            "missing_in_px4_msgs": self.missing_in_px4_msgs,
            "extra_in_px4_msgs": self.extra_in_px4_msgs,
            "details": self.details,
        }


def _consts(m: MsgDef) -> dict:
    return {k: v for k, v in m.constants.items() if k != "MESSAGE_VERSION"}


def compare(px4: dict[str, MsgDef], ros: dict[str, MsgDef], only: set[str] | None = None) -> CompatReport:
    names = sorted(only if only is not None else set(px4))
    ident, const_only, fmis, vmis, missing, details = [], [], [], [], [], {}
    for n in names:
        if n not in px4:
            continue
        if n not in ros:
            missing.append(n)
            continue
        a, b = px4[n], ros[n]
        if a.version != b.version:
            vmis.append(n)
            details[n] = {"px4_version": a.version, "px4_msgs_version": b.version}
        if a.field_signature != b.field_signature:
            fmis.append(n)
            details.setdefault(n, {})["fields"] = {
                "only_px4": [f"{t} {f}" for t, f in a.fields if (t, f) not in b.fields],
                "only_px4_msgs": [f"{t} {f}" for t, f in b.fields if (t, f) not in a.fields],
            }
        elif _consts(a) != _consts(b):
            ca, cb = _consts(a), _consts(b)
            const_only.append(n)
            details.setdefault(n, {})["constants"] = {
                "only_px4": sorted(set(ca) - set(cb)),
                "only_px4_msgs": sorted(set(cb) - set(ca)),
                "changed": sorted(k for k in set(ca) & set(cb) if ca[k] != cb[k]),
            }
        elif a.version == b.version:
            ident.append(n)
    extra = sorted(set(ros) - set(px4)) if only is None else []
    return CompatReport(len(names), ident, const_only, fmis, vmis, missing, extra, details)
