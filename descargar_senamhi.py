#!/usr/bin/env python3
"""Descarga las lecturas horarias, del 31/12/2026 00:00 al 01/01/2027 07:00, de las estaciones automáticas de SENAMHI en d03.

Fuente: Observatorio de SENAMHI, https://observatorio.senamhi.gob.pe/investigadores/datos
SENAMHI publica estos datos sin control de calidad. Escribe datos/senamhi_estaciones_horario.csv.
"""
import csv
import json
import time
import urllib.request
from datetime import datetime

API = "https://servicios.senamhi.gob.pe/api/station/stations"
PERIODOS = ("202612", "202701")
DESDE, HASTA = datetime(2026, 12, 31), datetime(2027, 1, 1, 7)
CAJA = (-12.55, -11.47, -77.56, -76.46)          # lat min, lat max, lon min, lon max de d03
CAMPOS = {"TEMPERATURA": "t_c", "LLUVIA": "lluvia_mm_h", "VIENTO_DIRECCION": "viento_dir_grados",
          "VIENTO_VELOCIDAD": "viento_ms", "HUMEDAD": "humedad_pct"}


def pedir(ruta):
    with urllib.request.urlopen(f"{API}/{ruta}", timeout=30) as r:
        return json.load(r)["data"]


filas = []
for e in pedir("actives"):
    la, lo = float(e["latitude"]), float(e["longitude"])
    if e["subTypeId"] != "A" or not (CAJA[0] < la < CAJA[1] and CAJA[2] < lo < CAJA[3]):
        continue
    cod, dia = {}, []
    for p in PERIODOS:
        d = pedir(f"{e['stationId']}/readings?period={p}") or {}
        cod.update({c["column"]: CAMPOS[c["code"]] for c in d.get("columns") or [] if c["code"] in CAMPOS})
        for x in d.get("readings") or []:
            h = datetime.strptime(f"{x['date']} {x['time']}", "%d/%m/%Y %H:%M")
            if DESDE <= h <= HASTA:
                dia.append((h, x))
    if not {"lluvia_mm_h", "t_c"} & set(cod.values()):
        continue
    print(f"{e['name']:28s} {len(dia)} horas")
    for h, x in dia:
        v = {cod[k["column"]]: k["value"] for k in x["values"] if k["column"] in cod}
        filas.append(dict(codigo=e["stationId"], estacion=e["name"].title(), lat=la, lon=lo,
                          altitud_m=e["altitude"], hora_local=f"{h:%Y-%m-%d %H:%M}",
                          **{c: v.get(c) for c in CAMPOS.values()}))
    time.sleep(0.3)

with open("datos/senamhi_estaciones_horario.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, filas[0].keys())
    w.writeheader()
    w.writerows(filas)
print(len(filas), "filas")
