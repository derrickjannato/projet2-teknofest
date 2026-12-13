# İP-9 · Mini yer istasyonu ve uçuş kaydı

ArduPilot SITL telemetrisini canlı gösteren ve SQLite veritabanına kaydeden yer istasyonu.

## Tablo şeması: `telemetri`

| Alan | Tip | Açıklama |
|---|---|---|
| zaman | REAL | Unix zamanı (s) |
| iha_id | INTEGER | MAVLink sistem kimliği |
| mod | TEXT | Uçuş modu |
| enlem, boylam | REAL | Derece |
| irtifa | REAL | Kalkış noktasına göre (m) |
| hiz | REAL | Yer hızı (m/s) |
| batarya | INTEGER | Kalan batarya (%) |

## Dosyalar

- `ortak.py`: şema ve MAVLink okuma
- `kaydedici.py`: veritabanına kayıt (port 14550, saniyede en çok 5 satır)
- `gosterge.py`: canlı grafik, mod/batarya, irtifa uyarısı (port 14551)
- `ozet.py`: uçuş süresi, en yüksek irtifa, kat edilen mesafe
- `ucus.db`: örnek veritabanı

## Çalıştırma

```bash
sudo apt install python3-tk
pip install -r requirements.txt

# 1. terminal: SITL + MAVProxy
./arducopter --model + --defaults copter.parm -I0
mavproxy.py --master tcp:127.0.0.1:5760 --out udp:127.0.0.1:14550 --out udp:127.0.0.1:14551 --out udp:127.0.0.1:14552

python3 kaydedici.py          # 2. terminal
python3 gosterge.py           # 3. terminal
python3 kare_ucus.py          # 4. terminal (Proje 1 uçuşu, udp:127.0.0.1:14552)
python3 ozet.py               # uçuştan sonra
```

## Ekran görüntüleri

<img width="1297" height="698" alt="Capture d&#39;écran 2026-12-14 000408" src="https://github.com/user-attachments/assets/6aaf80eb-0362-4c11-ab35-2fca2175b57d" />


## Kim ne yaptı

- Derrick Jannato: tüm çalışma (veritabanı, kayıt, canlı gösterim, özet, testler). Kod yazımında yapay zekâ (Claude) desteği kullanıldı.
