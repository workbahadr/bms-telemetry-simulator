import uuid

import streamlit as st

from bms.alarms import check
from bms.simulator import BatteryPack
from bms.storage import Storage

st.set_page_config(page_title="BMS Telemetri", page_icon="🔋", layout="wide")
store = Storage()


def reset(cells: int):
    st.session_state.pack = BatteryPack(cells)
    st.session_state.run_id = uuid.uuid4().hex[:8]
    st.session_state.active = set()


def advance(steps: int):
    pack = st.session_state.pack
    for _ in range(steps):
        readings = pack.step()
        alarms = check(readings)
        keys = {(a.kind, a.cell, a.level) for a in alarms}
        new = [a for a in alarms if (a.kind, a.cell, a.level) not in st.session_state.active]
        st.session_state.active = keys
        store.save(st.session_state.run_id, readings, new)


with st.sidebar:
    st.header("Kontrol")
    cells = st.slider("Hücre sayısı", 4, 16, 8)
    if "pack" not in st.session_state or len(st.session_state.pack.soc) != cells:
        reset(cells)
    running = st.toggle("Simülasyonu çalıştır")
    speed = st.slider("Saniyedeki adım (1 adım = 10 sn)", 1, 20, 5)
    pack = st.session_state.pack
    pack.load = st.slider("Akım (A)", 1.0, 30.0, 10.0)

    st.subheader("Arıza enjeksiyonu")
    options = [None, *range(cells)]
    label = lambda i: "Yok" if i is None else f"Hücre {i + 1}"
    pack.overheat_cell = st.selectbox("Aşırı ısınan hücre", options, format_func=label)
    pack.leak_cell = st.selectbox("Kaçak yapan hücre", options, format_func=label)
    if st.button("Sıfırla"):
        reset(cells)
        st.rerun()

st.title("🔋 BMS Telemetri Paneli")
st.caption("Tüm veriler simülasyondur; gerçek bir bataryadan alınmamıştır.")


@st.fragment(run_every=1.0 if running else None)
def dashboard():
    if running:
        advance(speed)
    run_id = st.session_state.run_id
    df = store.readings(run_id, last_steps=300)
    if df.empty:
        st.info("Başlamak için soldaki anahtarı açın.")
        return

    latest = df[df.step == df.step.max()]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Paket gerilimi", f"{latest.voltage.sum():.2f} V")
    c2.metric("Ortalama SoC", f"%{latest.soc.mean() * 100:.1f}")
    c3.metric("En yüksek sıcaklık", f"{latest.temperature.max():.1f} °C")
    c4.metric("Gerilim farkı", f"{(latest.voltage.max() - latest.voltage.min()) * 1000:.0f} mV")

    active = sorted(st.session_state.active)
    if not active:
        st.success("Aktif alarm yok")
    for kind, cell, level in active:
        (st.error if level == "KRİTİK" else st.warning)(f"{level}: {kind} (Hücre {cell})")

    for column, title in [("voltage", "Gerilim (V)"), ("temperature", "Sıcaklık (°C)")]:
        st.subheader(title)
        chart = df.pivot(index="step", columns="cell", values=column)
        chart.columns = [f"Hücre {c:02d}" for c in chart.columns]
        st.line_chart(chart)

    st.subheader("Alarm geçmişi")
    log = store.alarms(run_id)
    log.columns = ["Adım", "Alarm", "Hücre", "Seviye", "Değer"]
    st.dataframe(log, hide_index=True)


dashboard()

if not running:
    data = store.readings(st.session_state.run_id)
    if not data.empty:
        st.download_button("Verileri CSV indir", data.to_csv(index=False), "telemetri.csv", "text/csv")
