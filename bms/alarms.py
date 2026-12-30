"""Eşik tabanlı alarm kuralları."""
from dataclasses import dataclass

from .simulator import Reading

TEMP_WARN, TEMP_CRIT = 45.0, 60.0
V_MIN, V_MAX = 3.0, 4.25
SPREAD_WARN, SPREAD_CRIT = 0.05, 0.15


@dataclass(frozen=True)
class Alarm:
    kind: str
    cell: int
    level: str      # "UYARI" veya "KRİTİK"
    value: float


def check(readings: list[Reading]) -> list[Alarm]:
    alarms = []
    for r in readings:
        if r.temperature >= TEMP_WARN:
            level = "KRİTİK" if r.temperature >= TEMP_CRIT else "UYARI"
            alarms.append(Alarm("Aşırı sıcaklık", r.cell, level, r.temperature))
        if r.voltage < V_MIN:
            alarms.append(Alarm("Düşük gerilim", r.cell, "KRİTİK", r.voltage))
        elif r.voltage > V_MAX:
            alarms.append(Alarm("Yüksek gerilim", r.cell, "KRİTİK", r.voltage))

    mean = sum(r.voltage for r in readings) / len(readings)
    spread = max(r.voltage for r in readings) - min(r.voltage for r in readings)
    if spread >= SPREAD_WARN:
        worst = max(readings, key=lambda r: abs(r.voltage - mean))
        level = "KRİTİK" if spread >= SPREAD_CRIT else "UYARI"
        alarms.append(Alarm("Hücre dengesizliği", worst.cell, level, round(spread, 3)))
    return alarms
