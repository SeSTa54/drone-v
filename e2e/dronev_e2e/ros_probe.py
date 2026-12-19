"""ROS 2 tarafı: keşif, abonelik kaydı, QoS uyum denemesi, komut gönderme (rclpy + px4_msgs gerekir).

QoS kuralları (DDS): PX4 uXRCE-DDS yazıcıları BEST_EFFORT + TRANSIENT_LOCAL + KEEP_LAST
(src/modules/uxrce_dds_client/utilities.hpp). RELIABLE abonelik bu yazıcıyla UYUMSUZdur (veri gelmez);
BEST_EFFORT + VOLATILE abonelik uyumludur. Yayıncılar için px4_ros_com örneklerindeki profil kullanılır.
"""

from __future__ import annotations

import importlib
import re
import threading
import time
from collections import defaultdict

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)

try:  # Jazzy
    from rclpy.event_handler import SubscriptionEventCallbacks
except ImportError:  # pragma: no cover - eski dağıtımlar
    from rclpy.qos_event import SubscriptionEventCallbacks

SENSOR_QOS = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.VOLATILE,
    history=HistoryPolicy.KEEP_LAST,
    depth=50,
)
PX4_PUB_QOS = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
)

_VER = re.compile(r"^(.*?)(?:_v(\d+))?$")


def msg_class(type_name: str):
    """'VehicleStatus' veya 'px4_msgs/msg/VehicleStatus' -> sınıf."""
    short = type_name.split("/")[-1]
    return getattr(importlib.import_module("px4_msgs.msg"), short)


def split_version(topic: str) -> tuple[str, int]:
    m = _VER.match(topic)
    return m.group(1), int(m.group(2) or 0)


class Recorder:
    def __init__(self, keep_fields=None):
        self.recv: list[float] = []
        self.stamp: list[int] = []
        self.latest = None
        self.keep_fields = keep_fields
        self.samples: list[tuple[float, object]] = []  # (wall, msg) seyreltilmiş

    def __call__(self, msg):
        now = time.time()
        self.recv.append(now)
        self.stamp.append(int(getattr(msg, "timestamp", 0)))
        self.latest = msg
        if not self.samples or now - self.samples[-1][0] >= 0.05:
            self.samples.append((now, msg))

    def window(self, t0: float, t1: float):
        idx = [i for i, t in enumerate(self.recv) if t0 <= t <= t1]
        return [self.recv[i] for i in idx], [self.stamp[i] for i in idx]


class Px4RosProbe(Node):
    def __init__(self, namespace: str = ""):
        super().__init__("dronev_e2e_probe")
        self.ns = namespace
        self.rec: dict[str, Recorder] = {}
        self.subs = {}
        self.pubs = {}
        self.topic_map: dict[str, str] = {}  # temel ad (/fmu/out/vehicle_status) -> gerçek ad (_v4)
        self.lock = threading.Lock()
        self.acks: list[tuple[float, object]] = []

    # ---- keşif -------------------------------------------------------------------------------
    def graph(self) -> dict:
        topics = dict(self.get_topic_names_and_types())
        nodes = self.get_node_names_and_namespaces()
        services = dict(self.get_service_names_and_types())
        return {"topics": topics, "nodes": [f"{ns.rstrip('/')}/{n}" for n, ns in nodes], "services": services}

    def wait_for_topics(self, prefixes=("/fmu/out/",), min_count: int = 10, timeout: float = 60.0) -> dict:
        t0 = time.time()
        g = {}
        while time.time() - t0 < timeout:
            g = self.graph()
            n = sum(1 for t in g["topics"] if t.startswith(prefixes))
            if n >= min_count:
                break
            time.sleep(0.5)
        g["wait_s"] = round(time.time() - t0, 2)
        for t in g.get("topics", {}):
            base, _ = split_version(t)
            self.topic_map[base] = t
        return g

    def resolve(self, base: str) -> str | None:
        return self.topic_map.get(base)

    def publisher_qos(self, topic: str) -> list[dict]:
        out = []
        for info in self.get_publishers_info_by_topic(topic):
            q = info.qos_profile
            out.append(
                {
                    "node": f"{info.node_namespace.rstrip('/')}/{info.node_name}",
                    "reliability": q.reliability.name,
                    "durability": q.durability.name,
                    "history": q.history.name,
                    "depth": q.depth,
                    "type": info.topic_type,
                }
            )
        return out

    # ---- abonelik ----------------------------------------------------------------------------
    def record(self, base: str, type_name: str) -> str | None:
        topic = self.resolve(base)
        if topic is None:
            return None
        if topic in self.subs:
            return topic
        r = Recorder()
        self.rec[base] = r
        self.subs[topic] = self.create_subscription(msg_class(type_name), topic, r, SENSOR_QOS)
        return topic

    def qos_probe(self, base: str, type_name: str, reliability, durability, duration: float = 4.0) -> dict:
        topic = self.resolve(base)
        if topic is None:
            return {"error": "topic yok"}
        got = [0]
        events = []
        cbs = SubscriptionEventCallbacks(incompatible_qos=lambda e: events.append(e.last_policy_kind.name))
        qos = QoSProfile(reliability=reliability, durability=durability, history=HistoryPolicy.KEEP_LAST, depth=10)
        sub = self.create_subscription(
            msg_class(type_name), topic, lambda _m: got.__setitem__(0, got[0] + 1), qos, event_callbacks=cbs
        )
        time.sleep(duration)
        self.destroy_subscription(sub)
        return {
            "reliability": reliability.name,
            "durability": durability.name,
            "received": got[0],
            "incompatible_qos_events": len(events),
            "policies": sorted(set(events)),
        }

    # ---- yayın / komut ----------------------------------------------------------------------
    def pub(self, base: str, type_name: str):
        topic = self.resolve(base) or base
        if topic not in self.pubs:
            self.pubs[topic] = self.create_publisher(msg_class(type_name), topic, PX4_PUB_QOS)
        return self.pubs[topic]

    def now_us(self) -> int:
        return int(self.get_clock().now().nanoseconds / 1000)

    def vehicle_command(self, command: int, **params) -> float:
        m = msg_class("VehicleCommand")()
        for k, v in params.items():
            setattr(m, k, float(v))
        m.command = int(command)
        m.target_system = 1
        m.target_component = 1
        m.source_system = 1
        m.source_component = 1
        m.from_external = True
        m.timestamp = self.now_us()
        t = time.time()
        self.pub("/fmu/in/vehicle_command", "VehicleCommand").publish(m)
        return t

    def wait_ack(self, command: int, after: float, timeout: float = 3.0):
        """`after` anından sonra gelen, komut numarası eşleşen ilk VehicleCommandAck: (alış anı, mesaj)."""
        t0 = time.time()
        while time.time() - t0 < timeout:
            for t, msg in list(self.acks):
                if t >= after and int(msg.command) == int(command):
                    return t, msg
            time.sleep(0.005)
        return None, None

    def record_acks(self) -> str | None:
        topic = self.resolve("/fmu/out/vehicle_command_ack")
        if topic is None:
            return None
        r = Recorder()
        self.rec["/fmu/out/vehicle_command_ack"] = r

        def cb(msg):
            self.acks.append((time.time(), msg))
            r(msg)

        self.subs[topic] = self.create_subscription(msg_class("VehicleCommandAck"), topic, cb, SENSOR_QOS)
        return topic


def make_executor():
    """Python rclpy'de MultiThreadedExecutor ~300 msj/s üstünde alıcı tarafında kayıp üretir (bulut ön
    denemesi, 2026-12-19). Jazzy'deki EventsExecutor (rclpy.experimental) tercih edilir; yoksa tek iş parçacıklı."""
    try:
        from rclpy.experimental import EventsExecutor

        return EventsExecutor(), "EventsExecutor"
    except ImportError:
        from rclpy.executors import SingleThreadedExecutor

        return SingleThreadedExecutor(), "SingleThreadedExecutor"


class ProbeRuntime:
    """rclpy başlat, düğümü arka planda döndür, kapat."""

    def __init__(self, domain_id: int):
        self.domain_id = domain_id
        self.node: Px4RosProbe | None = None
        self.exec = None
        self.thread: threading.Thread | None = None

    def __enter__(self) -> Px4RosProbe:
        rclpy.init(domain_id=self.domain_id)
        self.node = Px4RosProbe()
        self.exec, self.kind = make_executor()
        self.node.executor_kind = self.kind
        self.exec.add_node(self.node)
        self.thread = threading.Thread(target=self.exec.spin, daemon=True)
        self.thread.start()
        return self.node

    def __exit__(self, *exc):
        try:
            self.exec.shutdown()
            self.node.destroy_node()
        finally:
            rclpy.try_shutdown()
        return False


def by_type_counts(recorders: dict) -> dict:
    out = defaultdict(int)
    for k, r in recorders.items():
        out[k] = len(r.recv)
    return dict(out)
