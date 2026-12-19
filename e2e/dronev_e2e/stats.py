"""Topic frekansı, boşluk (veri kaybı) ve gecikme istatistikleri (saf Python/NumPy).

Kayıp tahmini: PX4 mesajlarında sıra numarası yok. Ardışık `timestamp` (PX4 µs, uXRCE zaman
senkronuyla ajan saatine çevrilmiş) farkları medyan periyodun 1.5 katını aşarsa aradaki eksik
örnek sayısı round(boşluk / periyot) - 1 kabul edilir (eşik `gap_factor`). Bu bir **tahmindir**: kaynak olayla
yayınlıyorsa (ör. vehicle_status) düzensiz aralık kayıp sayılabilir; bu yüzden olay tabanlı
topic'lerde kayıp eşiği uygulanmaz (bkz. `runner.TOPIC_EXPECTATIONS`).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np


@dataclass
class RateStats:
    count: int
    wall_hz: float  # alıcı tarafı duvar saatiyle frekans
    stamp_hz: float  # mesaj zaman damgasıyla (PX4/sim zamanı) frekans
    median_period_s: float
    jitter_s: float  # periyot standart sapması
    max_gap_s: float
    gaps: int  # eşiği aşan ve alışta da görülen boşluk sayısı
    stamp_jumps: int  # yalnız damgada görülen boşluk (zaman senkronu ofset düzeltmesi)
    est_missing: int  # boşluklardan tahmini eksik örnek
    est_loss_ratio: float  # est_missing / (count + est_missing)
    duplicates: int  # aynı zaman damgasıyla tekrar gelen örnek
    non_monotonic: int  # geri giden zaman damgası

    def as_dict(self) -> dict:
        return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in asdict(self).items()}


def rate_stats(recv_wall_s, stamps_us, gap_factor: float = 1.5) -> RateStats:
    """recv_wall_s: alış anları (s, duvar saati); stamps_us: mesaj timestamp'leri (µs).

    gap_factor: boşluk eşiği (x medyan periyot). PX4 rate_limit uygulanan topic'lerde kaynak periyodu sınırın
    katı değilse aralıklar doğal olarak 1x/2x dizilir (ör. 8/16 ms); bu topic'lerde 2.5 kullanılır."""
    rw = np.asarray(recv_wall_s, dtype=float)
    st = np.asarray(stamps_us, dtype=np.int64)
    n = len(st)
    if n < 3:
        return RateStats(n, 0.0, 0.0, float("nan"), float("nan"), float("nan"), 0, 0, 0, 0.0, 0, 0)
    d = np.diff(st).astype(float) * 1e-6
    duplicates = int(np.sum(d == 0))
    non_mono = int(np.sum(d < 0))
    dr = np.diff(rw)
    pos = d[d > 0]
    if len(pos) == 0:
        return RateStats(n, 0.0, 0.0, float("nan"), float("nan"), float("nan"), 0, 0, 0, 0.0, duplicates, non_mono)
    med = float(np.median(pos))
    # Boşluk yalnız alış zaman çizelgesinde de görünüyorsa kayıp sayılır. uXRCE zaman senkronu ofseti
    # düzelttiğinde damgalar sıçrar ama mesajlar aralıksız gelir (VM katalog koşusu, 2026-12-19): bu "damga
    # sıçraması" olarak ayrı sayılır. DDS mesajları toplu teslim edebildiğinden gerçek bir kayıp nadiren
    # sıçrama sanılabilir (alt tahmin yönünde hata).
    big_mask = d > gap_factor * med
    recv_also = dr > 0.5 * d
    loss_mask = big_mask & recv_also
    jumps = int(np.sum(big_mask & ~recv_also))
    big = d[loss_mask]
    missing = int(np.sum(np.round(big / med) - 1))
    wall_span = float(rw[-1] - rw[0])
    stamp_span = float((st[-1] - st[0]) * 1e-6)
    return RateStats(
        count=n,
        wall_hz=(n - 1) / wall_span if wall_span > 0 else 0.0,
        stamp_hz=(n - 1) / stamp_span if stamp_span > 0 else 0.0,
        median_period_s=med,
        jitter_s=float(np.std(pos)),
        max_gap_s=float(np.max(pos)),
        gaps=len(big),
        stamp_jumps=jumps,
        est_missing=missing,
        est_loss_ratio=missing / (n + missing) if (n + missing) else 0.0,
        duplicates=duplicates,
        non_monotonic=non_mono,
    )


def latency_stats(recv_wall_s, stamps_us) -> dict:
    """Alış anı - mesaj zaman damgası (ms). Zaman senkronu ajan saatine göre olduğundan aynı makinede
    anlamlıdır; lockstep'te RTF < 1 iken senkron filtresinin izleme hatasını da içerir (üst sınır)."""
    rw = np.asarray(recv_wall_s, dtype=float)
    st = np.asarray(stamps_us, dtype=float) * 1e-6
    if len(rw) == 0:
        return {"count": 0}
    lat = (rw - st) * 1e3
    return {
        "count": len(lat),
        "p50_ms": round(float(np.percentile(lat, 50)), 3),
        "p95_ms": round(float(np.percentile(lat, 95)), 3),
        "p99_ms": round(float(np.percentile(lat, 99)), 3),
        "max_ms": round(float(np.max(lat)), 3),
        "min_ms": round(float(np.min(lat)), 3),
    }


def summary(values) -> dict:
    a = np.asarray([v for v in values if v is not None], dtype=float)
    if len(a) == 0:
        return {"count": 0}
    return {
        "count": len(a),
        "mean": round(float(np.mean(a)), 4),
        "min": round(float(np.min(a)), 4),
        "p05": round(float(np.percentile(a, 5)), 4),
        "p50": round(float(np.percentile(a, 50)), 4),
        "p95": round(float(np.percentile(a, 95)), 4),
        "max": round(float(np.max(a)), 4),
    }
