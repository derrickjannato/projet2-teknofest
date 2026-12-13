"""Kaydedici, gösterge ve özet programlarının ortak ayarları."""
from pymavlink import mavutil

VERITABANI = "ucus.db"

SEMA = """
CREATE TABLE IF NOT EXISTS telemetri (
    zaman   REAL    NOT NULL,  -- Unix zamanı (s)
    iha_id  INTEGER NOT NULL,  -- MAVLink sistem kimliği
    mod     TEXT,              -- uçuş modu
    enlem   REAL,              -- derece
    boylam  REAL,              -- derece
    irtifa  REAL,              -- kalkış noktasına göre (m)
    hiz     REAL,              -- yer hızı (m/s)
    batarya INTEGER            -- kalan batarya (%)
)
"""


class Telemetri:
    """MAVLink mesajlarını birleştirip son durumu tutar."""

    def __init__(self, adres):
        self.baglanti = mavutil.mavlink_connection(adres)
        self.mod = "?"
        self.batarya = None

    def isle(self, m):
        """Konum mesajı gelince bir kayıt (dict) döndürür, yoksa None."""
        tip = m.get_type()
        # Yer istasyonunun (MAVProxy) heartbeat'ini atla
        if tip == "HEARTBEAT" and m.type != mavutil.mavlink.MAV_TYPE_GCS:
            self.mod = mavutil.mode_string_v10(m)
        elif tip == "SYS_STATUS":
            self.batarya = m.battery_remaining if m.battery_remaining >= 0 else None
        elif tip == "GLOBAL_POSITION_INT":
            return {
                "iha_id": m.get_srcSystem(),
                "mod": self.mod,
                "enlem": m.lat / 1e7,
                "boylam": m.lon / 1e7,
                "irtifa": m.relative_alt / 1000.0,
                "hiz": (m.vx ** 2 + m.vy ** 2) ** 0.5 / 100.0,
                "batarya": self.batarya,
            }
        return None
