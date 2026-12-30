from bms.alarms import check
from bms.simulator import BatteryPack
from bms.storage import Storage


def run(pack, steps):
    for _ in range(steps):
        readings = pack.step()
    return readings


def test_healthy_pack_has_no_alarms():
    pack = BatteryPack(seed=1)
    for _ in range(2000):
        assert check(pack.step()) == []


def test_overheat_detected():
    pack = BatteryPack(seed=1)
    pack.overheat_cell = 2
    alarms = check(run(pack, 200))
    assert any(a.kind == "Aşırı sıcaklık" and a.cell == 3 for a in alarms)


def test_imbalance_detected():
    pack = BatteryPack(seed=1)
    pack.leak_cell = 0
    alarms = check(run(pack, 60))
    assert any(a.kind == "Hücre dengesizliği" and a.cell == 1 for a in alarms)


def test_storage_roundtrip(tmp_path):
    store = Storage(str(tmp_path / "t.db"))
    readings = BatteryPack(cells=4, seed=1).step()
    store.save("a", readings, [])
    assert len(store.readings("a")) == 4
    assert store.readings("b").empty
