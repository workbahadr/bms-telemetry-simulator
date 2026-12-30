"""Seri bağlı hücrelerden oluşan basitleştirilmiş batarya paketi simülatörü."""
import random
from dataclasses import dataclass

import numpy as np

CAPACITY_AH = 20.0
RESISTANCE_OHM = 0.01
HEAT_CAPACITY = 500.0   # J/K
COOLING = 0.5           # W/K
AMBIENT_C = 25.0
FAULT_HEAT_W = 25.0
FAULT_LEAK = 0.002      # adım başına kaybedilen SoC oranı


@dataclass
class Reading:
    step: int
    cell: int
    voltage: float
    current: float      # pozitif: deşarj, negatif: şarj
    temperature: float
    soc: float


def ocv(soc: float) -> float:
    """SoC değerinden açık devre gerilimi (yaklaşık Li-ion eğrisi)."""
    return float(np.interp(soc, [0, 0.1, 0.2, 0.5, 0.8, 0.9, 1],
                           [3.0, 3.45, 3.6, 3.75, 3.98, 4.08, 4.18]))


class BatteryPack:
    def __init__(self, cells: int = 8, dt: float = 10.0, seed: int | None = None):
        if cells < 2:
            raise ValueError("En az 2 hücre gerekli")
        self.rng = random.Random(seed)
        self.dt = dt
        self.step_no = 0
        self.load = 10.0
        self.discharging = True
        self.soc = [0.8] * cells
        self.temp = [AMBIENT_C] * cells
        self.overheat_cell: int | None = None
        self.leak_cell: int | None = None

    def step(self) -> list[Reading]:
        if self.discharging and min(self.soc) <= 0.2:
            self.discharging = False
        elif not self.discharging and max(self.soc) >= 0.9:
            self.discharging = True
        current = self.load if self.discharging else -self.load
        self.step_no += 1
        readings = []
        for i in range(len(self.soc)):
            self.soc[i] -= current * self.dt / 3600 / CAPACITY_AH
            if i == self.leak_cell:
                self.soc[i] -= FAULT_LEAK
            self.soc[i] = min(max(self.soc[i], 0.0), 1.0)

            heat = current**2 * RESISTANCE_OHM
            if i == self.overheat_cell:
                heat += FAULT_HEAT_W
            cooling = COOLING * (self.temp[i] - AMBIENT_C)
            self.temp[i] += (heat - cooling) * self.dt / HEAT_CAPACITY

            voltage = ocv(self.soc[i]) - current * RESISTANCE_OHM
            readings.append(Reading(
                self.step_no, i + 1,
                round(voltage + self.rng.gauss(0, 0.002), 4),
                round(current + self.rng.gauss(0, 0.05), 3),
                round(self.temp[i] + self.rng.gauss(0, 0.1), 2),
                round(self.soc[i], 4),
            ))
        return readings
