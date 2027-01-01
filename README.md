# WRF a 1 km: Año Nuevo 2027 en Lima

Análisis de temperatura, precipitación y viento de una simulación WRF de 24 horas,
del 31/12/2026 07:00 al 01/01/2027 07:00, hora local (HL = UTC−5).

> Es un pronóstico del modelo y **no se ha contrastado con observaciones**.
> No reemplaza los avisos oficiales de SENAMHI.

## Resultados principales

- **Medianoche en Lima: cálida y sin lluvia.** Entre 24,8 y 26,2 °C en las localidades
  costeras, con viento de 2 a 4 m/s, sobre todo del sur.
- **Temperatura:** máximas de 28 a 30 °C en la costa, entre las 11:00 y las 13:00. La noche casi
  no refresca: las mínimas quedan entre 24,5 y 25,6 °C.
- **Precipitación:** nada apreciable en la costa. Llueve en la sierra, y el 76 % cae entre las
  13:00 y las 19:00. Por encima de 3500 m la media es de 31 mm en 24 h.
- **Viento:** brisa del sur con máximo hacia las 14:00 (de 4,5 a 6 m/s en la ciudad), que se debilita
  por la noche.

| Localidad | Altura en el modelo (m) | T máx (°C) | T mín (°C) | T a medianoche (°C) | Viento máx (m/s) | Viento a medianoche | Lluvia 24 h (mm) |
|---|--:|--:|--:|--:|--:|---|--:|
| Ancón | 19 | 30,2 | 25,6 | 26,2 | 6,1 | 2,5 m/s S | 0,0 |
| Callao | 22 | 29,6 | 25,3 | 25,4 | 5,7 | 3,7 m/s S | 0,0 |
| Lima (centro) | 141 | 29,2 | 24,6 | 24,9 | 5,8 | 3,4 m/s S | 0,0 |
| Miraflores | 78 | 29,4 | 24,9 | 25,0 | 5,3 | 3,7 m/s SE | 0,0 |
| San Juan de Lurigancho | 232 | 30,3 | 24,5 | 24,8 | 4,6 | 1,8 m/s S | 0,0 |
| La Molina | 260 | 30,3 | 24,6 | 25,3 | 5,3 | 3,0 m/s E | 0,0 |
| Lurín | 13 | 28,3 | 25,2 | 25,4 | 4,3 | 3,0 m/s S | 0,0 |
| Chosica | 913 | 28,1 | 21,0 | 22,7 | 6,6 | 1,2 m/s SO | 0,0 |
| San Pedro de Casta | 2907 | 15,6 | 12,2 | 12,8 | 5,1 | 0,3 m/s N | 5,5 |

Valores del punto de grilla de 1 km más cercano, a partir de salidas horarias instantáneas. El
viento es el sostenido a 10 m; la corrida no guardó ráfagas.

## Simulación

![Dominios y localidades](figuras/01_dominios.png)

| | |
|---|---|
| Modelo | WRF-ARW 4.6.1, 3 dominios anidados con retroalimentación |
| Resolución | 9 km (d01), 3 km (d02), 1 km (d03); 45 niveles verticales |
| Forzante | GFS, ciclo 31/12/2026 12 UTC, cada 3 h |
| Microfísica | Thompson |
| Cúmulos | Kain-Fritsch solo en d01; explícita en d02 y d03 |
| Capa límite y capa superficial | MYNN |
| Suelo | Noah, sin esquema urbano |
| Radiación | RRTMG |
| Salidas | horarias, 25 por dominio |

La configuración completa está en [`namelists/`](namelists/).

## Temperatura

![Mapas de temperatura](figuras/02_temperatura_mapas.png)
![Series de temperatura](figuras/03_temperatura_series.png)

- **La costa se calienta pronto.** La media de la costa (tierra por debajo de 300 m) llega a 29,0 °C
  a las 12:00 y luego baja despacio. El punto más cálido de d03 alcanza 31,6 °C, al norte de Ancón.
- **El mar limita el enfriamiento nocturno.** La temperatura del mar es de 25,5 °C en d03 y el aire
  de la costa se estabiliza cerca de 24,5 °C en la madrugada. La amplitud diaria es de solo 3 a 6 °C.
- **El relieve domina el resto.** Chosica baja hasta 21,0 °C y San Pedro de Casta no pasa de 15,6 °C.
  El mínimo de d03 es 1,2 °C, a 4605 m.

## Precipitación

![Mapas de precipitación](figuras/04_precipitacion_mapas.png)
![Precipitación por altitud y hora](figuras/05_precipitacion_altitud_hora.png)

| Altitud | Media (mm) | Percentil 95 (mm) | Máximo (mm) | Área con ≥ 1 mm | Área con ≥ 10 mm |
|---|--:|--:|--:|--:|--:|
| 0–500 m | 0,0 | 0,1 | 0,4 | 0 % | 0 % |
| 500–1500 m | 0,1 | 0,3 | 7,9 | 2 % | 0 % |
| 1500–2500 m | 2,2 | 11,0 | 36,5 | 39 % | 6 % |
| 2500–3500 m | 12,8 | 36,4 | 80,1 | 91 % | 48 % |
| ≥ 3500 m | 30,9 | 59,8 | 76,3 | 100 % | 99 % |

- **El límite es claro:** casi no llueve por debajo de 1500 m, y la lluvia crece con la altitud.
- **Es lluvia de tarde.** El pico en la sierra es de 16:00 a 17:00 y a medianoche prácticamente ha
  cesado.
- **Hay núcleos intensos.** El máximo de d03 es de 80 mm en 24 h, a 3459 m, en la sierra al
  noreste de Lima, y el máximo horario es de 34 mm. La ubicación exacta de estos núcleos convectivos es
  poco predecible: interesa más la zona que el punto.
- **A escala regional (d01)** llueve en gran parte de la sierra y la selva, con un máximo de 152 mm en la
  vertiente oriental.

## Viento

![Mapas de viento](figuras/06_viento_mapas.png)
![Series de viento](figuras/07_viento_series.png)

- **Sobre el mar** sopla del sur y sureste, con una media de 5 a 6,6 m/s durante todo el periodo.
  El máximo es de 9,6 m/s, junto a la costa al norte del Callao, a las 14:00.
- **En la costa** la brisa refuerza el viento durante el día: la media pasa de 3,3 m/s a las 08:00 a
  5,4 m/s a las 14:00, y baja a 2,9 m/s a medianoche.
- **En el valle del Rímac** el viento sube desde el suroeste por la tarde, con 6,6 m/s en Chosica a
  las 13:00. Por la noche casi se detiene.
- **En La Molina** cambia de suroeste a este hacia las 18:00, lo que apunta a un flujo nocturno que
  baja de los cerros.

## Limitaciones

- **Sin verificación.** Faltaría comparar con estaciones, por ejemplo el METAR del aeropuerto
  Jorge Chávez y las estaciones de SENAMHI.
- **Una sola corrida.** No hay ensamble, así que no se puede estimar la incertidumbre.
- **Arranque del modelo.** La hora 0 es la condición inicial interpolada y se excluye de los valores
  extremos. Las primeras horas también están afectadas por el ajuste del modelo, y la lluvia de la
  mañana puede estar subestimada.
- **Bordes de los dominios.** Se excluyen 10 celdas por lado de todas las estadísticas. Importa: el
  máximo bruto de lluvia en d03 (113 mm) está a 5 celdas del borde norte y no se considera fiable. En
  el mapa de lluvia, la línea discontinua marca la zona utilizada.
- **Mar fijo.** La temperatura del mar viene de GFS y no cambia durante la corrida. Si es demasiado
  alta, las noches costeras también lo serán.
- **Ciudad simplificada.** Sin esquema urbano, la isla de calor de Lima no está bien representada.

## Reproducir

```bash
pip install -r requirements.txt
python analisis_wrf.py --dir ~/Z_WRF/test/em_real
```

Con `--dir` se indica la carpeta de los `wrfout_d0*`. Estos archivos (unos 4,7 GB) no están en el
repositorio por su tamaño.

| Ruta | Contenido |
|---|---|
| `analisis_wrf.py` | Lectura, controles, tablas y figuras |
| `datos/localidades_resumen.csv` | Extremos y valores a medianoche por localidad |
| `datos/localidades_horario.csv` | Serie horaria por localidad |
| `datos/zonas_horario_d03.csv` | Medias horarias de mar, costa y sierra |
| `datos/precipitacion_por_altitud.csv` | Lluvia por franja de altitud |
| `datos/resumen_dominios.json` | Extremos de cada dominio |

**Definiciones.** Costa: tierra por debajo de 300 m. Sierra: tierra desde 1500 m. Precipitación:
`RAINC + RAINNC + RAINSH`, última salida menos la primera. Viento: U10 y V10 rotados a norte
verdadero.
