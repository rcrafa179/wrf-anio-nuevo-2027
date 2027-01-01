#!/usr/bin/env python3
"""Análisis de temperatura, precipitación y viento de la corrida WRF de Año Nuevo 2027 (Lima).

Uso:
    python analisis_wrf.py --dir ~/Z_WRF/test/em_real

Lee los wrfout_d0{1,2,3}_* (un archivo por hora) y escribe figuras/ y datos/.
"""
import argparse
import csv
import glob
import json
import os
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, ListedColormap
from netCDF4 import Dataset

UTC_A_LOCAL = timedelta(hours=-5)          # hora de Perú
MAR_HGT = 50.0                             # agua por encima de esto = laguna altoandina, no mar
COSTA_HGT = 300.0
SIERRA_HGT = 1500.0
MARGEN = 10                                # celdas del borde excluidas de las estadísticas

# nombre: (lat, lon); se usa el punto de grilla más cercano de d03, sin interpolar
LOCALIDADES = {
    "Ancón": (-11.770, -77.170),
    "Callao": (-12.022, -77.114),
    "Lima (centro)": (-12.046, -77.043),
    "Miraflores": (-12.121, -77.030),
    "San Juan de Lurigancho": (-11.980, -77.000),
    "La Molina": (-12.080, -76.940),
    "Lurín": (-12.274, -76.870),
    "Chosica": (-11.940, -76.700),
    "San Pedro de Casta": (-11.758, -76.598),
}
SERIES = {"Callao": "#257de0", "La Molina": "#f47230",
          "Chosica": "#00b894", "San Pedro de Casta": "#f2a600"}
FRANJAS = [(0, 500), (500, 1500), (1500, 2500), (2500, 3500), (3500, 6000)]

TINTA, TINTA2, GRILLA = "#191919", "#666666", "#e4e4e4"
AZUL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
NARANJA = ["#fff3ea", "#fdd3b8", "#fbaa7c", "#f47230", "#c9501a", "#8f3510", "#571d07"]

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TINTA2,
    "text.color": TINTA, "xtick.color": TINTA2, "ytick.color": TINTA2,
    "axes.titlesize": 11, "axes.titleweight": "bold", "figure.dpi": 150,
    "savefig.bbox": "tight", "axes.spines.top": False, "axes.spines.right": False,
})


def leer(carpeta, dom):
    """Devuelve los campos horarios de un dominio, en hora local y con viento rotado a norte verdadero."""
    archivos = sorted(glob.glob(os.path.join(os.path.expanduser(carpeta), f"wrfout_{dom}_*")))
    if not archivos:
        raise SystemExit(f"No hay wrfout_{dom}_* en {carpeta}")
    d = {k: [] for k in ("t2", "u", "v", "pcp", "sst", "hora")}
    for f in archivos:
        with Dataset(f) as nc:
            g = lambda v: np.ma.filled(nc[v][0].astype("f8"), np.nan)
            d["hora"].append(datetime.strptime(nc["Times"][0].tobytes().decode(),
                                               "%Y-%m-%d_%H:%M:%S") + UTC_A_LOCAL)
            d["t2"].append(g("T2") - 273.15)
            u, v, c, s = g("U10"), g("V10"), g("COSALPHA"), g("SINALPHA")
            d["u"].append(u * c - v * s)
            d["v"].append(v * c + u * s)
            d["sst"].append(g("SST") - 273.15)
            d["pcp"].append(g("RAINC") + g("RAINNC") + g("RAINSH"))
            if len(d["hora"]) == 1:
                d.update(lat=g("XLAT"), lon=g("XLONG"), hgt=g("HGT"), tierra=g("LANDMASK") == 1)
    for k in ("t2", "u", "v", "pcp", "sst"):
        d[k] = np.array(d[k])
        assert np.isfinite(d[k]).all(), f"{dom}: valores no finitos en {k}"
    pasos = {b - a for a, b in zip(d["hora"], d["hora"][1:])}
    assert pasos == {timedelta(hours=1)}, f"{dom}: hay huecos temporales {pasos}"
    d["ws"] = np.hypot(d["u"], d["v"])
    d["total"] = d["pcp"][-1] - d["pcp"][0]      # los contadores de WRF son monótonos
    d["es_mar"] = ~d["tierra"] & (d["hgt"] < MAR_HGT)          # para dibujar la costa
    # Cerca del borde del nido los campos arrastran ruido de la frontera: fuera de toda estadística.
    d["nucleo"] = np.zeros_like(d["tierra"])
    d["nucleo"][MARGEN:-MARGEN, MARGEN:-MARGEN] = True
    d["tierra"] = d["tierra"] & d["nucleo"]
    d["mar"] = d["es_mar"] & d["nucleo"]
    d["costa"] = d["tierra"] & (d["hgt"] < COSTA_HGT)
    d["sierra"] = d["tierra"] & (d["hgt"] >= SIERRA_HGT)
    return d


def punto(d, lat, lon):
    dist = (d["lat"] - lat) ** 2 + ((d["lon"] - lon) * np.cos(np.radians(lat))) ** 2
    return np.unravel_index(dist.argmin(), dist.shape)


def direccion(u, v):
    """Dirección meteorológica (de dónde viene), en grados."""
    return np.degrees(np.arctan2(-u, -v)) % 360


def rumbo(g):
    return ["N", "NE", "E", "SE", "S", "SO", "O", "NO"][int((g + 22.5) % 360 // 45)]


# ------------------------------------------------------------------ figuras
def mapa(ax, d, campo, cmap, norm):
    m = ax.pcolormesh(d["lon"], d["lat"], campo, cmap=cmap, norm=norm, shading="nearest", rasterized=True)
    ax.contour(d["lon"], d["lat"], d["es_mar"].astype(float), [0.5], colors=TINTA, linewidths=0.9)
    ax.set_aspect(1 / np.cos(np.radians(d["lat"].mean())))
    ax.set_xlim(d["lon"].min(), d["lon"].max())
    ax.set_ylim(d["lat"].min(), d["lat"].max())
    alto = np.ptp(d["lat"])
    paso = 2 if alto > 4 else 1 if alto > 2 else 0.25
    for eje, letra in ((ax.xaxis, "O"), (ax.yaxis, "S")):
        eje.set_major_locator(plt.MultipleLocator(paso))
        eje.set_major_formatter(lambda x, _, l=letra: f"{abs(x):.{2 if paso < 1 else 0}f}°{l}".replace(".", ","))
    ax.tick_params(labelsize=8, length=2)
    for s in ax.spines.values():
        s.set_visible(True)
    return m


def relieve(ax, d, rotulos=False):
    c = ax.contour(d["lon"], d["lat"], d["hgt"], [1000, 2000, 3000, 4000],
                   colors="#555555", linewidths=0.45, alpha=0.8)
    if rotulos:
        ax.clabel(c, fontsize=6, fmt="%d")


def escala(colores, niveles, debajo=None):
    """Colormap por bandas; el último nivel se extiende hacia arriba."""
    base = LinearSegmentedColormap.from_list("x", colores)
    cm = ListedColormap(base(np.linspace(0, 1, len(niveles))))
    cm.set_over(colores[-1])
    cm = ListedColormap(cm(np.arange(len(niveles) - 1)))
    cm.set_over(colores[-1])
    cm.set_under(debajo or colores[0])
    return cm, BoundaryNorm(niveles, cm.N)


def guardar(fig, nombre):
    fig.savefig(os.path.join("figuras", nombre), facecolor="white")
    plt.close(fig)
    print("figura", nombre)


def fig_dominio(D):
    fig, ax = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
    niv = [0, 250, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000]
    cm, no = escala(["#f4f4f4", "#c9c9c9", "#8f8f8f", "#4a4a4a"], niv)
    for a, k, t in ((ax[0], "d01", "Dominios anidados: 9, 3 y 1 km"), (ax[1], "d03", "d03 (1 km) y localidades")):
        d = D[k]
        m = mapa(a, d, np.where(d["es_mar"], np.nan, d["hgt"]), cm, no)
        a.set_facecolor("#dcebfb")
        a.set_title(t)
    for k in ("d02", "d03"):
        la, lo = D[k]["lat"], D[k]["lon"]
        x0, x1, y0, y1 = lo.min(), lo.max(), la.min(), la.max()
        ax[0].plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color="#ec4647", lw=1.6)
        ax[0].text(x0, y1 + 0.06, k, fontsize=9, weight="bold")
    izquierda = {"Callao": 6, "Ancón": 0, "Miraflores": 0, "Lurín": 0, "Lima (centro)": -4, "San Pedro de Casta": 0}
    for n, (la, lo) in LOCALIDADES.items():
        ax[1].plot(lo, la, "o", ms=6, mfc="#ec4647", mec="white", mew=1.2)
        iz = n in izquierda
        ax[1].annotate(n, (lo, la), xytext=(-6 if iz else 6, izquierda.get(n, 0)), textcoords="offset points", fontsize=7.5,
                       ha="right" if iz else "left", va="center",
                       bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.8))
    fig.colorbar(m, ax=ax, label="Altura del terreno (m)", shrink=0.85)
    guardar(fig, "01_dominios.png")


def paneles(d, horas, campo, cm, no, etiqueta, titulo, nombre, flechas=False, extend="both"):
    fig, axs = plt.subplots(2, 2, figsize=(9.4, 9), layout="constrained", sharex=True, sharey=True)
    for a, h in zip(axs.flat, horas):
        i = [(x.day, x.hour) for x in d["hora"]].index(h)
        m = mapa(a, d, d[campo][i], cm, no)
        relieve(a, d)
        if flechas:
            s = (slice(4, None, 9),) * 2
            q = a.quiver(d["lon"][s], d["lat"][s], d["u"][i][s], d["v"][i][s], scale=110, width=0.0035, color=TINTA)
            a.quiverkey(q, 0.86, 1.035, 5, "5 m/s", labelpos="E", fontproperties={"size": 8})
        a.set_title(d["hora"][i].strftime("%d/%m  %H:%M") + " HL", loc="left")
    fig.colorbar(m, ax=axs, label=etiqueta, shrink=0.7, extend=extend)
    fig.suptitle(titulo, fontsize=13, weight="bold")
    guardar(fig, nombre)


def eje_horas(ax, horas):
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=range(0, 24, 3)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H"))
    ax.set_xlim(horas[0], horas[-1])
    ax.set_xlabel("Hora local (31/12 → 01/01)")
    ax.grid(axis="y", color=GRILLA, lw=0.8)
    ax.yaxis.set_major_formatter(lambda x, _: f"{x:g}".replace(".", ","))
    ax.set_axisbelow(True)
    mn = datetime(2027, 1, 1)
    ax.axvline(mn, color=TINTA2, lw=1, ls=(0, (4, 3)))
    ax.annotate("medianoche", (mn, 1), xycoords=("data", "axes fraction"), xytext=(4, -10),
                textcoords="offset points", fontsize=8, color=TINTA2)


def fig_series(d, campo, ylabel, titulo, nombre):
    fig, ax = plt.subplots(figsize=(9, 4.4), layout="constrained")
    for n, c in SERIES.items():
        k = punto(d, *LOCALIDADES[n])
        ax.plot(d["hora"], d[campo][(slice(None),) + k], color=c, lw=2, label=f"{n} ({d['hgt'][k]:.0f} m)")
    eje_horas(ax, d["hora"])
    ax.set_ylabel(ylabel)
    if campo == "ws":
        ax.set_ylim(0)
    fig.suptitle(titulo, fontsize=13, weight="bold")
    fig.legend(loc="outside lower center", ncols=4, frameon=False, fontsize=9)
    guardar(fig, nombre)


def fig_lluvia_mapas(D):
    niv = [0.5, 1, 2, 5, 10, 20, 30, 50, 75, 100]
    cm, no = escala(AZUL, niv, debajo="#ffffff")
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), layout="constrained")
    for a, k, t in ((axs[0], "d01", "d01 · 9 km"), (axs[1], "d03", "d03 · 1 km")):
        m = mapa(a, D[k], D[k]["total"], cm, no)
        if k == "d03":
            relieve(a, D[k], True)
            i = np.unravel_index(np.where(D[k]["nucleo"], D[k]["total"], -1).argmax(), D[k]["total"].shape)
            la, lo, g = D[k]["lat"], D[k]["lon"], MARGEN
            x0, x1, y0, y1 = lo[g, g], lo[g, -g - 1], la[g, g], la[-g - 1, g]
            a.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=TINTA2, lw=1, ls=(0, (4, 3)))
            x, y = D[k]["lon"][i], D[k]["lat"][i]
            a.plot(x, y, "o", ms=9, mfc="none", mec="#ec4647", mew=1.8)
            a.annotate(f"máx. {D[k]['total'][i]:.0f} mm", (x, y), xytext=(-10, 0), textcoords="offset points",
                       ha="right", va="center", fontsize=8.5, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.5))
        a.set_title(t, loc="left")
    fig.colorbar(m, ax=axs, label="Precipitación en 24 h (mm); blanco: < 0,5", extend="max", shrink=0.85,
                 ticks=niv, format=lambda x, _: f"{x:g}".replace(".", ","))
    fig.suptitle("Precipitación acumulada, 31/12 07:00 → 01/01 07:00 HL", fontsize=13, weight="bold")
    guardar(fig, "04_precipitacion_mapas.png")


def fig_lluvia_perfil(d, bandas):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained", width_ratios=[1, 1.5])
    y = np.arange(len(bandas))
    val = [b["media_mm"] for b in bandas]
    axs[0].barh(y, val, height=0.6, color="#257de0")
    for i, v in zip(y, val):
        axs[0].text(v + 0.4, i, f"{v:.1f}".replace(".", ","), va="center", fontsize=9)
    axs[0].set_yticks(y, [b["franja"] for b in bandas])
    axs[0].set_xlim(0, max(val) * 1.15)
    axs[0].set_xlabel("Media de 24 h sobre tierra (mm)")
    axs[0].set_title("Por altitud del terreno", loc="left")
    inc = np.diff(d["pcp"], axis=0)[:, d["sierra"]].mean(axis=1)
    centro = [h + timedelta(minutes=30) for h in d["hora"][:-1]]
    axs[1].bar(centro, inc, width=0.8 / 24, color="#257de0")
    eje_horas(axs[1], d["hora"])
    axs[1].set_ylabel("mm por hora")
    axs[1].set_title("Por hora, media de la sierra (≥ 1500 m)", loc="left")
    fig.suptitle("¿Dónde y cuándo llueve? (d03, 1 km)", fontsize=13, weight="bold")
    guardar(fig, "05_precipitacion_altitud_hora.png")


# ------------------------------------------------------------------ tablas
def escribir(nombre, filas):
    with open(os.path.join("datos", nombre), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, filas[0].keys())
        w.writeheader()
        w.writerows(filas)
    print("tabla ", nombre)


def tablas(D):
    d = D["d03"]
    hl = [h.strftime("%Y-%m-%d %H:%M") for h in d["hora"]]
    # La hora 0 es la condición inicial interpolada, no pronóstico: no cuenta para los extremos.
    imax, imin = (lambda x: 1 + x[1:].argmax()), (lambda x: 1 + x[1:].argmin())
    i0 = d["hora"].index(datetime(2027, 1, 1))
    horario, resumen = [], []
    for n, (la, lo) in LOCALIDADES.items():
        k = punto(d, la, lo)
        s = (slice(None),) + k
        t, w, p, di = d["t2"][s], d["ws"][s], d["pcp"][s], direccion(d["u"][s], d["v"][s])
        for i, h in enumerate(hl):
            horario.append(dict(localidad=n, hora_local=h, t2_c=round(t[i], 2), viento_ms=round(w[i], 2),
                                direccion_grados=round(di[i]), precip_acum_mm=round(p[i], 3)))
        resumen.append(dict(
            localidad=n, lat_grilla=round(d["lat"][k], 4), lon_grilla=round(d["lon"][k], 4),
            altura_modelo_m=round(d["hgt"][k]), t_max_c=round(t[1:].max(), 1), hora_t_max=hl[imax(t)][5:],
            t_min_c=round(t[1:].min(), 1), hora_t_min=hl[imin(t)][5:], t_medianoche_c=round(t[i0], 1),
            viento_max_ms=round(w[1:].max(), 1), hora_viento_max=hl[imax(w)][5:],
            viento_medianoche_ms=round(w[i0], 1), direccion_medianoche=rumbo(di[i0]),
            precip_24h_mm=round(d["total"][k], 2)))
    escribir("localidades_horario.csv", horario)
    escribir("localidades_resumen.csv", resumen)

    bandas = []
    for a, b in FRANJAS:
        m = d["tierra"] & (d["hgt"] >= a) & (d["hgt"] < b)
        x = d["total"][m]
        bandas.append(dict(franja=f"{a}–{b} m" if b < 6000 else f"≥ {a} m", celdas=int(m.sum()),
                           media_mm=round(x.mean(), 2), p95_mm=round(np.percentile(x, 95), 1),
                           max_mm=round(x.max(), 1), pct_area_1mm=round(100 * (x >= 1).mean(), 1),
                           pct_area_10mm=round(100 * (x >= 10).mean(), 1)))
    escribir("precipitacion_por_altitud.csv", bandas)

    zonas = []
    for i, h in enumerate(hl):
        f = dict(hora_local=h)
        for z in ("mar", "costa", "sierra"):
            m = d[z]
            f[f"t2_{z}_c"] = round(d["t2"][i][m].mean(), 2)
            f[f"viento_{z}_ms"] = round(d["ws"][i][m].mean(), 2)
            f[f"precip_acum_{z}_mm"] = round(d["pcp"][i][m].mean(), 3)
        zonas.append(f)
    escribir("zonas_horario_d03.csv", zonas)

    res = {}
    for k, x in D.items():
        N = x["nucleo"]
        inc = np.diff(x["pcp"], axis=0)
        t2, ws = x["t2"][1:], x["ws"][1:]
        km = np.unravel_index(np.where(N, x["total"], -1).argmax(), N.shape)
        ki = np.unravel_index(np.where(N, inc, -1).argmax(), inc.shape)
        kw = np.unravel_index(np.where(x["tierra"], ws, -1).argmax(), ws.shape)
        km_w = np.unravel_index(np.where(x["mar"], ws, -1).argmax(), ws.shape)
        kt = np.unravel_index(np.where(N, t2, -99).argmax(), t2.shape)
        kn = np.unravel_index(np.where(N, t2, 99).argmin(), t2.shape)
        sitio = lambda q: dict(lat=round(float(x["lat"][q]), 3), lon=round(float(x["lon"][q]), 3),
                               altura_m=round(float(x["hgt"][q])))
        hh = lambda q: str(x["hora"][q])
        res[k] = dict(
            t2_max=dict(c=round(float(t2[kt]), 1), hora=hh(kt[0] + 1), **sitio(kt[1:])),
            t2_min=dict(c=round(float(t2[kn]), 1), hora=hh(kn[0] + 1), **sitio(kn[1:])),
            precip_max_24h=dict(mm=round(float(x["total"][km]), 1), **sitio(km)),
            precip_max_1h=dict(mm=round(float(inc[ki]), 1), fin=hh(ki[0] + 1), **sitio(ki[1:])),
            precip_p99_24h=round(float(np.percentile(x["total"][N], 99)), 1),
            viento_max_tierra=dict(ms=round(float(ws[kw]), 1), hora=hh(kw[0] + 1), **sitio(kw[1:])),
            viento_max_mar=dict(ms=round(float(ws[km_w]), 1), hora=hh(km_w[0] + 1), **sitio(km_w[1:])))
    inc = np.diff(d["pcp"], axis=0)[:, d["sierra"]].mean(axis=1)
    # Solo d03: en d01 "costa" incluiría la selva baja, al este de los Andes.
    res["d03"]["precip_media_24h"] = {z: round(float(d["total"][d[z]].mean()), 2) for z in ("mar", "costa", "sierra")}
    sst = d["sst"][:, d["mar"]].mean(axis=1)
    res["d03"]["tsm_media_c"] = dict(inicio=round(float(sst[0]), 2), fin=round(float(sst[-1]), 2))
    res["d03"]["pct_lluvia_sierra_13_a_19HL"] = round(float(100 * inc[6:12].sum() / inc.sum()), 1)
    with open("datos/resumen_dominios.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("tabla  resumen_dominios.json")
    return bandas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="~/Z_WRF/test/em_real", help="carpeta con los wrfout")
    a = ap.parse_args()
    os.makedirs("figuras", exist_ok=True)
    os.makedirs("datos", exist_ok=True)
    D = {k: leer(a.dir, k) for k in ("d01", "d02", "d03")}
    bandas = tablas(D)
    d = D["d03"]
    horas = [(31, 12), (31, 18), (1, 0), (1, 6)]
    fig_dominio(D)
    cm, no = escala(NARANJA, list(range(4, 33, 2)))
    paneles(d, horas, "t2", cm, no, "Temperatura a 2 m (°C)", "Temperatura a 2 m (d03, 1 km)",
            "02_temperatura_mapas.png")
    fig_series(d, "t2", "Temperatura a 2 m (°C)", "Temperatura a 2 m por localidad", "03_temperatura_series.png")
    fig_lluvia_mapas(D)
    fig_lluvia_perfil(d, bandas)
    cm, no = escala(AZUL, list(range(0, 11)))
    paneles(d, [(31, 9), (31, 14), (1, 0), (1, 6)], "ws", cm, no, "Viento a 10 m (m/s)",
            "Viento a 10 m (d03, 1 km)", "06_viento_mapas.png", flechas=True, extend="max")
    fig_series(d, "ws", "Viento a 10 m (m/s)", "Viento a 10 m por localidad", "07_viento_series.png")


if __name__ == "__main__":
    main()
