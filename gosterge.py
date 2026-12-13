"""Canlı gösterge: uçuş haritası, irtifa grafiği, animasyonlu drone ve irtifa uyarısı."""
import argparse
import math
import random
import time

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, DrawingArea
from matplotlib.patches import Circle

from ortak import Telemetri

NEON, PEMBE, BEYAZ, KOYU = "#00e5ff", "#ff2e88", "#e8f1ff", "#070b1f"
MERKEZLER = [(10, 10), (50, 10), (10, 50), (50, 50)]


def drone_ekle(ax):
    """Dört pervaneli drone simgesi çizer; (kutu, pervaneler) döndürür."""
    alan = DrawingArea(60, 60)
    for x, y in MERKEZLER:
        alan.add_artist(Line2D([30, x], [30, y], color=BEYAZ, lw=3))
        alan.add_artist(Circle((x, y), 10, fc=NEON, alpha=0.2, ec=NEON, lw=1.2))
    pervaneler = [Line2D([], [], color=BEYAZ, lw=2) for _ in MERKEZLER]
    for p in pervaneler:
        alan.add_artist(p)
    alan.add_artist(Circle((30, 30), 8, fc=KOYU, ec=NEON, lw=2))
    alan.add_artist(Circle((30, 30), 3, fc=PEMBE, ec="none"))
    kutu = AnnotationBbox(alan, (0, 0), frameon=False, zorder=10)
    ax.add_artist(kutu)
    return kutu, pervaneler


def arka_plan(ax, baslik):
    """Gece gökyüzü: renk geçişi ve yıldızlar."""
    renkler = LinearSegmentedColormap.from_list("gece", ["#3b1259", "#14204d", KOYU])
    ax.imshow(np.linspace(0, 1, 256).reshape(-1, 1), cmap=renkler, origin="lower",
              extent=(0, 1, 0, 1), transform=ax.transAxes, aspect="auto", zorder=0)
    r = random.Random(7)
    ax.scatter([r.random() for _ in range(90)], [r.random() for _ in range(90)],
               s=[r.uniform(1, 10) for _ in range(90)], c="white", alpha=0.6,
               transform=ax.transAxes, zorder=1)
    ax.set_title(baslik, color=BEYAZ, fontweight="bold")
    ax.tick_params(colors=BEYAZ)
    ax.grid(color="white", alpha=0.12)
    for kenar in ax.spines.values():
        kenar.set_color(NEON)


def neon_cizgi(ax, renk):
    return [ax.plot([], [], color=renk, lw=w, alpha=a, zorder=3)[0]
            for w, a in ((9, 0.15), (5, 0.3), (2, 1.0))]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adres", default="udp:127.0.0.1:14551")
    p.add_argument("--uyari", type=float, default=15.0, help="irtifa uyarı eşiği (m)")
    a = p.parse_args()

    tel = Telemetri(a.adres)
    t0 = time.time()
    zamanlar, irtifalar, dogu, kuzey = [], [], [], []
    durum = {"kayit": None, "ev": None, "yazdirma": 0.0}

    fig, (harita, grafik) = plt.subplots(1, 2, figsize=(13, 6.5), facecolor=KOYU)
    fig.subplots_adjust(left=0.06, right=0.97, bottom=0.1, top=0.8)
    arka_plan(harita, "UÇUŞ HARİTASI (m)")
    arka_plan(grafik, "İRTİFA (m) - ZAMAN (s)")
    grafik.axhline(a.uyari, color=PEMBE, ls="--", label=f"uyarı eşiği {a.uyari:g} m")
    grafik.legend(loc="upper right", facecolor=KOYU, edgecolor=NEON, labelcolor=BEYAZ)
    harita.plot(0, 0, "x", color=PEMBE, ms=10, mew=3, zorder=3)
    iz, egri = neon_cizgi(harita, NEON), neon_cizgi(grafik, NEON)
    drone_h, drone_g = drone_ekle(harita), drone_ekle(grafik)
    harita.set_xlim(-8, 28)
    harita.set_ylim(-8, 28)
    harita.set_aspect("equal", adjustable="datalim")
    grafik.set_xlim(0, 30)
    grafik.set_ylim(-2, a.uyari + 4)
    yazi = fig.text(0.5, 0.91, "veri bekleniyor...", ha="center", va="center", color=BEYAZ,
                    fontsize=14, fontfamily="monospace",
                    bbox={"fc": "#111a3a", "ec": NEON, "boxstyle": "round,pad=0.8"})

    def guncelle(kare):
        while (m := tel.baglanti.recv_match(blocking=False)) is not None:
            k = tel.isle(m)
            if not k:
                continue
            ev = durum["ev"] = durum["ev"] or (k["enlem"], k["boylam"])
            durum["kayit"] = k
            zamanlar.append(time.time() - t0)
            irtifalar.append(k["irtifa"])
            kuzey.append((k["enlem"] - ev[0]) * 111320)
            dogu.append((k["boylam"] - ev[1]) * 111320 * math.cos(math.radians(ev[0])))
        k = durum["kayit"]
        if k is None:
            return
        for c in iz:
            c.set_data(dogu, kuzey)
        for c in egri:
            c.set_data(zamanlar, irtifalar)
        grafik.set_xlim(0, max(30, zamanlar[-1] * 1.08))
        grafik.set_ylim(-2, max(a.uyari + 4, max(irtifalar) + 4))
        for (kutu, pervaneler), konum in ((drone_h, (dogu[-1], kuzey[-1])),
                                          (drone_g, (zamanlar[-1], irtifalar[-1]))):
            kutu.xy = kutu.xybox = konum
            aci = kare * (1.3 if k["irtifa"] > 0.3 else 0)  # havadayken pervaneler döner
            dx, dy = 9 * math.cos(aci), 9 * math.sin(aci)
            for cizgi, (x, y) in zip(pervaneler, MERKEZLER):
                cizgi.set_data([x - dx, x + dx], [y - dy, y + dy])
        batarya = "?" if k["batarya"] is None else f"%{k['batarya']}"
        metin = (f"MOD: {k['mod']}  |  BATARYA: {batarya}  |  "
                 f"İRTİFA: {k['irtifa']:.1f} m  |  HIZ: {k['hiz']:.1f} m/s")
        yuksek = k["irtifa"] > a.uyari
        yazi.set_text(metin + ("\nUYARI: eşik aşıldı!" if yuksek else ""))
        yazi.set_color(PEMBE if yuksek else BEYAZ)
        if time.time() - durum["yazdirma"] >= 1:
            durum["yazdirma"] = time.time()
            print(metin, flush=True)

    anim = FuncAnimation(fig, guncelle, interval=100, cache_frame_data=False)
    plt.show()


if __name__ == "__main__":
    main()
