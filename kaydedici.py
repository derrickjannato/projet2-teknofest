"""SITL telemetrisini SQLite veritabanına kaydeder. Durdurmak için Ctrl+C."""
import argparse
import sqlite3
import time

from ortak import SEMA, VERITABANI, Telemetri


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adres", default="udp:127.0.0.1:14550")
    p.add_argument("--db", default=VERITABANI)
    p.add_argument("--aralik", type=float, default=0.2, help="kayıt aralığı (s)")
    a = p.parse_args()

    db = sqlite3.connect(a.db)
    db.execute(SEMA)
    tel = Telemetri(a.adres)
    son, sayac = {}, 0
    print(f"{a.adres} dinleniyor, kayıt: {a.db}")

    try:
        while True:
            m = tel.baglanti.recv_match(blocking=True, timeout=1)
            if m is None:
                continue
            k = tel.isle(m)
            simdi = time.time()
            if k is None or simdi - son.get(k["iha_id"], 0) < a.aralik:
                continue
            son[k["iha_id"]] = simdi
            db.execute(
                "INSERT INTO telemetri VALUES "
                "(:zaman, :iha_id, :mod, :enlem, :boylam, :irtifa, :hiz, :batarya)",
                {"zaman": simdi, **k},
            )
            db.commit()
            sayac += 1
            if sayac % 25 == 0:
                print(f"{sayac} satır kaydedildi")
    except KeyboardInterrupt:
        print(f"\nBitti. Toplam {sayac} satır.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
