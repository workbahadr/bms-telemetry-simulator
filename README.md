# 🔋 BMS Telemetri Simülatörü

Seri bağlı bir batarya paketinin gerilim, akım, sıcaklık ve SoC verilerini simüle eden, SQLite'a kaydeden ve Streamlit panelinde canlı izleyen Python projesi.

> Veriler tamamen simülasyondur. Model ve eşikler eğitim amaçlı basitleştirilmiştir; gerçek bir batarya yönetiminde kullanılmamalıdır.

## Özellikler
- 4–16 hücreli paket, otomatik şarj/deşarj döngüsü
- Arıza enjeksiyonu: aşırı ısınan hücre, kaçak yapan hücre
- Alarmlar: aşırı sıcaklık (45 / 60 °C), gerilim sınırları (3,00–4,25 V), hücre dengesizliği (50 / 150 mV)
- Alarm geçmişi ve CSV dışa aktarma
- pytest testleri

## Kurulum (Python 3.10+)
```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Test
```bash
pytest
```

## Yapı
```
app.py             Streamlit paneli
bms/simulator.py   Hücre modeli
bms/alarms.py      Alarm kuralları
bms/storage.py     SQLite katmanı
tests/             Testler
```

## Model
Gerilim = OCV(SoC) − I·R. Sıcaklık, I²R ısınması ve ortama doğrusal soğuma ile hesaplanır.
