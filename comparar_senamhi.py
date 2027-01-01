#!/usr/bin/env python3
"""Compara la corrida WRF con las estaciones y los pronósticos de SENAMHI.

Uso: python descargar_senamhi.py && python comparar_senamhi.py --dir ~/Z_WRF/test/em_real

Usa el punto de grilla más cercano, sin corregir por altitud, y solo las horas con dato observado
entre las 08:00 del 31/12 y las 07:00 del 01/01 (la hora 0 del modelo es la condición inicial).
"""
import argparse
import csv
from collections import defaultdict
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import numpy as np

from analisis_wrf import eje_horas, escribir, guardar, leer, punto

WRF, OBS = "#257de0", "#f47230"
NOMBRES = {"Campo De Marte": "Campo de Marte", "San Juan De Lurigancho": "San Juan de Lurigancho",
           "San Martin De Porres": "San Martín de Porres", "San Mateo De Otao": "San Mateo de Otao",
           "Santiago De Tuna": "Santiago de Tuna", "Villa Maria Del Triunfo": "Villa María del Triunfo",
           "Pantanos De Villa": "Pantanos de Villa"}
# zona de SENAMHI: (dominio, puntos). Canta, Matucana, Huarochirí y Casapalca: coordenadas de sus estaciones.
ZONAS = {
    "Lima Oeste / Callao": ("d03", [(-12.022, -77.114), (-12.046, -77.043), (-12.121, -77.030)]),
    "Lima Este": ("d03", [(-12.080, -76.940), (-11.980, -77.000), (-12.043, -76.971)]),
    "Chosica": ("d03", [(-11.930, -76.690)]),
    "Canta": ("d02", [(-11.471, -76.626)]),
    "Matucana": ("d02", [(-11.839, -76.378)]),
    "Huarochirí": ("d02", [(-12.139, -76.234)]),
    "Casapalca": ("d02", [(-11.638, -76.233)]),
}

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--dir", default="~/Z_WRF/test/em_real")
a = ap.parse_args()
D = {k: leer(a.dir, k) for k in ("d02", "d03")}
d = D["d03"]
num = lambda x: float(x) if x not in ("", None) else np.nan
r1 = lambda x, n=1: "" if x is None or not np.isfinite(x) else round(float(x), n)

# ---------------------------------------------------------------- estaciones
est = defaultdict(dict)
meta = {}
for r in csv.DictReader(open("datos/senamhi_estaciones_horario.csv", encoding="utf-8")):
    n = NOMBRES.get(r["estacion"], r["estacion"])
    est[n][datetime.strptime(r["hora_local"], "%Y-%m-%d %H:%M")] = r
    meta[n] = (float(r["lat"]), float(r["lon"]), int(r["altitud_m"]))

S, filas = {}, []
for n, o in est.items():
    la, lo, alt = meta[n]
    k = punto(d, la, lo)
    i = [j for j, h in enumerate(d["hora"]) if j > 0 and h in o]
    hh = [d["hora"][j] for j in i]
    s = dict(hora=hh, alt=alt, hgt=d["hgt"][k])
    s["to"], s["wo"], s["ro"] = (np.array([num(o[h][c]) for h in hh]) for c in ("t_c", "viento_ms", "lluvia_mm_h"))
    s["tm"], s["wm"] = d["t2"][(i,) + k], d["ws"][(i,) + k]
    s["rm"] = np.array([d["pcp"][j][k] - d["pcp"][j - 1][k] for j in i])
    hay = {c: np.isfinite(s[c]).any() for c in ("to", "wo", "ro")}
    if not any(hay.values()):
        continue
    S[n] = s
    mn = next((j for j, h in enumerate(hh) if h == datetime(2027, 1, 1)), None)
    md = np.array([h >= datetime(2027, 1, 1) for h in hh]) & np.isfinite(s["to"])      # madrugada
    y, x = k
    v = d["pcp"][:, y - 5:y + 6, x - 5:x + 6]
    v = v[i[-1]] - v[0]
    ok = np.isfinite(s["to"])
    filas.append(dict(
        estacion=n, altitud_m=alt, altura_modelo_m=round(s["hgt"]), horas=len(i), hasta=f"{hh[-1]:%d/%m %H:%M}",
        t_max_obs=r1(np.nanmax(s["to"])) if hay["to"] else "", t_max_wrf=r1(s["tm"][ok].max()) if hay["to"] else "",
        t_medianoche_obs=r1(s["to"][mn]) if mn is not None else "",
        t_medianoche_wrf=r1(s["tm"][mn]) if mn is not None and np.isfinite(s["to"][mn]) else "",
        t_min_madrugada_obs=r1(s["to"][md].min()) if md.any() else "",
        t_min_madrugada_wrf=r1(s["tm"][md].min()) if md.any() else "", horas_madrugada=int(md.sum()),
        t_sesgo=r1(np.nanmean(s["tm"] - s["to"])) if hay["to"] else "",
        t_error_abs=r1(np.nanmean(abs(s["tm"] - s["to"]))) if hay["to"] else "",
        viento_medio_obs=r1(np.nanmean(s["wo"])) if hay["wo"] else "",
        viento_medio_wrf=r1(s["wm"][np.isfinite(s["wo"])].mean()) if hay["wo"] else "",
        lluvia_obs_mm=r1(np.nansum(s["ro"])) if hay["ro"] else "", lluvia_wrf_mm=r1(s["rm"].sum()) if hay["ro"] else "",
        lluvia_wrf_entorno_11km=f"{v.min():.1f}–{v.max():.1f}" if hay["ro"] else "", en_margen=not d["nucleo"][k]))
filas.sort(key=lambda f: f["altitud_m"])
escribir("comparacion_estaciones.csv", filas)

grupo = lambda c, baja: np.concatenate([(s[c + "m"] - s[c + "o"]) for s in S.values() if (s["alt"] < 600) == baja])
for nom, baja in (("costa y valle bajo (<600 m)", True), ("sierra", False)):
    for c, u in (("t", "°C"), ("w", "m/s")):
        e = grupo(c, baja)
        e = e[np.isfinite(e)]
        print(f"{nom:28s} {c} sesgo {e.mean():+.2f} {u}, error abs. medio {abs(e).mean():.2f}, n={e.size}")
F = lambda *x: datetime(*x)
for franja, h0, h1 in (("día 31/12 08–18", F(2026, 12, 31, 8), F(2026, 12, 31, 18)),
                       ("noche 31/12 19–23", F(2026, 12, 31, 19), F(2026, 12, 31, 23)),
                       ("medianoche", F(2027, 1, 1, 0), F(2027, 1, 1, 0)),
                       ("madrugada 01/01 00–07", F(2027, 1, 1, 0), F(2027, 1, 1, 7))):
    for c, u in (("t", "°C"), ("w", "m/s")):
        o, w = (np.concatenate([s[c + q][[h0 <= h <= h1 for h in s["hora"]]]
                                for s in S.values() if s["alt"] < 600]) for q in "om")
        ok = np.isfinite(o)
        print(f"costa {c} {franja}:", f"sesgo {(w - o)[ok].mean():+.2f} {u} (WRF {w[ok].mean():.2f}, "
              f"estaciones {o[ok].mean():.2f}), n={ok.sum()}" if ok.any() else "sin datos todavía")
bajas = [s for s in S.values() if s["alt"] < 600]
print("viento medio costa obs/wrf", *(round(np.nanmean(np.concatenate([np.where(np.isfinite(s["wo"]), s[c], np.nan)
                                                                   for s in bajas])), 2) for c in ("wo", "wm")))

# ---------------------------------------------------------------- pronósticos de SENAMHI
pr = defaultdict(dict)
for r in csv.DictReader(open("datos/senamhi_pronosticos.csv", encoding="utf-8")):
    pr[r["zona"]][r["fecha"]] = r
m = d["hora"].index(datetime(2027, 1, 1))
filas = []
for z, (dom, pts) in ZONAS.items():
    x = D[dom]
    ks = [punto(x, *p) for p in pts]
    serie = lambda c, i: [x[c][i][k] for k in ks]
    tmax = np.max([serie("t2", i) for i in range(1, m + 1)], axis=0).mean()
    tmin = np.min([serie("t2", i) for i in range(m, len(x["hora"]))], axis=0).mean()
    ll = np.mean([x["pcp"][m][k] - x["pcp"][0][k] for k in ks])
    filas.append(dict(zona=z, dominio=dom, altura_modelo_m=round(np.mean([x["hgt"][k] for k in ks])),
                      t_max_3112_senamhi=pr[z]["2026-12-31"]["t_max_c"], t_max_3112_wrf=r1(tmax),
                      t_min_0101_senamhi=pr[z]["2027-01-01"]["t_min_c"], t_min_0101_wrf=r1(tmin),
                      condicion_3112_senamhi=pr[z]["2026-12-31"]["condicion"], lluvia_3112_wrf_mm=r1(ll)))
escribir("comparacion_pronosticos.csv", filas)
for f in filas:
    print(*f.values(), sep=" | ")
for k, x in D.items():
    t = (x["pcp"][m] - x["pcp"][0])[x["tierra"] & (x["hgt"] >= 2500)]
    print(k, f">=2500 m, 31/12 07–24 HL: media {t.mean():.0f}, mediana {np.median(t):.0f}, p90 {np.percentile(t, 90):.0f} mm;"
             f" <5: {100 * (t < 5).mean():.0f} %, 5–30: {100 * ((t >= 5) & (t <= 30)).mean():.0f} %, >30: {100 * (t > 30).mean():.0f} %")


# ---------------------------------------------------------------- figuras
FIN = max(s["hora"][-1] for s in S.values()) + timedelta(minutes=40)


def paneles(nombres, forma, tam, titulo, ylabel, nombre, dibujar, **k):
    fig, axs = plt.subplots(*forma, figsize=tam, layout="constrained", sharex=True, **k)
    for ax, n in zip(axs.flat, nombres):
        eje_horas(ax, S[n]["hora"])
        ax.set_xlim(datetime(2026, 12, 31, 7, 20), FIN)
        for t in list(ax.texts):
            t.remove()
        dibujar(ax, S[n])
        ax.set_xlabel("")
        ax.set_title(f"{n} ({S[n]['alt']} m)", loc="left")
    fig.supylabel(ylabel, fontsize=10, color="#666666")
    fig.supxlabel("Hora local (31/12 → 01/01)", fontsize=10, color="#666666")
    fig.suptitle(titulo, fontsize=13, weight="bold")
    fig.legend(*axs.flat[0].get_legend_handles_labels(), loc="outside lower right", ncols=2, frameon=False)
    guardar(fig, nombre)


def temp(ax, s):
    ax.plot(s["hora"], s["tm"], color=WRF, lw=2, label="WRF")
    ax.plot(s["hora"], s["to"], color=OBS, lw=2, marker="o", ms=4, label="Estación SENAMHI")


def lluvia(ax, s):
    x, b = np.array([(h - datetime(2026, 12, 31)).total_seconds() / 86400 for h in s["hora"]]), \
        (datetime(2026, 12, 31) - datetime(1970, 1, 1)).days
    ax.bar(b + x - 0.0085, s["rm"], 0.016, color=WRF, label="WRF")
    ax.bar(b + x + 0.0085, s["ro"], 0.016, color=OBS, label="Estación SENAMHI")
    ax.xaxis_date()
    ax.set_ylim(0, 10)                                # deja sitio al texto sobre las barras
    ax.text(0.02, 0.93, f"Total: WRF {s['rm'].sum():.1f} mm, estación {np.nansum(s['ro']):.1f} mm".replace(".", ","),
            transform=ax.transAxes, va="top", fontsize=9)


paneles(["Campo de Marte", "San Juan de Lurigancho", "Von Humboldt", "Ñaña", "Santiago de Tuna", "San Mateo de Otao"],
        (2, 3), (11.5, 6), "Temperatura: WRF y estaciones de SENAMHI", "Temperatura (°C)",
        "08_senamhi_temperatura.png", temp)
paneles(["San Mateo de Otao", "Santiago de Tuna", "Santa Eulalia", "Chosica"],
        (2, 2), (10, 6), "Lluvia por hora: WRF y estaciones de SENAMHI", "mm por hora",
        "09_senamhi_lluvia.png", lluvia, sharey=True)
