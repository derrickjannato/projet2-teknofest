"""Veritabanındaki uçuşun özetini çıkarır: süre, en yüksek irtifa, mesafe."""
import argparse
import math
import sqlite3

from ortak import VERITABANI

HAVADA = 0.5  # m, bunun üstü "uçuyor" sayılır
BOSLUK = 5.0  # s, daha uzun aralar ayrı oturumdur


def haversine(e1, b1, e2, b2):
    """İki koordinat arasındaki mesafe (m)."""
    f1, f2 = math.radians(e1), math.radians(e2)
    h = (math.sin((f2 - f1) / 2) ** 2
         + math.cos(f1) * math.cos(f2) * math.sin(math.radians(b2 - b1) / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(h))


def ozetle(satirlar):
    """satirlar: zamana göre sıralı (zaman, enlem, boylam, irtifa)."""
    sure = mesafe = 0.0
    for (t1, e1, b1, i1), (t2, e2, b2, i2) in zip(satirlar, satirlar[1:]):
        if t2 - t1 <= BOSLUK and max(i1, i2) > HAVADA:
            sure += t2 - t1
            mesafe += haversine(e1, b1, e2, b2)
    en_yuksek = max((s[3] for s in satirlar), default=0.0)
    return sure, en_yuksek, mesafe


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default=VERITABANI)
    a = p.parse_args()

    db = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    idler = [r[0] for r in db.execute("SELECT DISTINCT iha_id FROM telemetri")]
    if not idler:
        print("Veritabanı boş.")
    for iha in idler:
        satirlar = db.execute(
            "SELECT zaman, enlem, boylam, irtifa FROM telemetri "
            "WHERE iha_id = ? ORDER BY zaman", (iha,)).fetchall()
        sure, en_yuksek, mesafe = ozetle(satirlar)
        print(f"İHA {iha}: {len(satirlar)} satır")
        print(f"  Uçuş süresi      : {sure:.1f} s")
        print(f"  En yüksek irtifa : {en_yuksek:.1f} m")
        print(f"  Kat edilen mesafe: {mesafe:.1f} m")
    db.close()


if __name__ == "__main__":
    main()
