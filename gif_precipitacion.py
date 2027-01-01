#!/usr/bin/env python3
"""GIF del avance de la lluvia hora a hora (d02 y d03). Cada cuadro es la lluvia acumulada en una hora.

Uso: python gif_precipitacion.py --dir ~/Z_WRF/test/em_real
No se interpola entre salidas: el modelo solo guardó campos horarios.
"""
import argparse
import io

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from analisis_wrf import AZUL, TINTA, TINTA2, escala, leer, mapa, relieve

LUGARES = {"Lima": (-12.046, -77.043), "Chosica": (-11.930, -76.690), "San Mateo de Otao": (-11.847, -76.564)}

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--dir", default="~/Z_WRF/test/em_real")
ap.add_argument("--ms", type=int, default=600, help="milisegundos por cuadro")
a = ap.parse_args()
plt.rcParams["savefig.bbox"] = "standard"      # todos los cuadros deben medir lo mismo
D = {k: leer(a.dir, k) for k in ("d02", "d03")}
niv = [0.2, 0.5, 1, 2, 5, 10, 20, 30]
cm, no = escala(AZUL, niv, debajo="#ffffff")

cuadros = []
for i in range(len(D["d03"]["hora"]) - 1):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 5.4))
    fig.subplots_adjust(left=0.07, right=0.88, top=0.87, bottom=0.07, wspace=0.17)
    for ax, k, t in zip(axs, D, ("Región (d02, 3 km)", "Lima y su sierra (d03, 1 km)")):
        d = D[k]
        m = mapa(ax, d, d["pcp"][i + 1] - d["pcp"][i], cm, no)
        ax.set_title(t, loc="left")
        if k == "d03":
            relieve(ax, d)
        for n, (la, lo) in LUGARES.items():
            if k == "d02" and n != "Lima":
                continue
            ax.plot(lo, la, "o", ms=5, mfc="#ec4647", mec="white", mew=1)
            ax.annotate(n, (lo, la), xytext=(-6, 0), textcoords="offset points", ha="right", va="center",
                        fontsize=8, bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.8))
    cax = fig.add_axes([0.9, 0.12, 0.016, 0.66])
    fig.colorbar(m, cax=cax, extend="max", ticks=niv, format=lambda x, _: f"{x:g}".replace(".", ","),
                 label="mm en la hora")
    h0, h1 = D["d03"]["hora"][i], D["d03"]["hora"][i + 1]
    fig.text(0.07, 0.94, "Lluvia pronosticada por WRF", fontsize=13, weight="bold", color=TINTA)
    fig.text(0.88, 0.94, f"{h0:%d/%m/%Y}   {h0:%H:%M}–{h1:%H:%M} HL", fontsize=13, weight="bold", ha="right", color=TINTA)
    fig.add_artist(plt.Line2D([0.07, 0.88], [0.915, 0.915], color="#e4e4e4", lw=3))
    fig.add_artist(plt.Line2D([0.07, 0.07 + 0.81 * (i + 1) / (len(D["d03"]["hora"]) - 1)], [0.915, 0.915],
                              color=TINTA2, lw=3))
    b = io.BytesIO()
    fig.savefig(b, dpi=100, facecolor="white")
    plt.close(fig)
    cuadros.append(Image.open(b).convert("RGB"))

# Paleta común tomada del cuadro con más lluvia, para que los colores no parpadeen.
ref = max(cuadros, key=lambda q: np.asarray(q)[..., 2].astype(int).sum() * -1).quantize(255)
q = [c.quantize(palette=ref, dither=Image.Dither.NONE) for c in cuadros]
q[0].save("figuras/precipitacion.gif", save_all=True, append_images=q[1:], loop=0, optimize=True,
          duration=[a.ms] * (len(q) - 1) + [2000])
print(len(q), "cuadros", q[0].size)
