# WRF a 1 km: Año Nuevo 2027 en Lima

Análisis de temperatura, precipitación y viento de una simulación WRF de 24 horas,
del 31/12/2026 07:00 al 01/01/2027 07:00, hora local (HL = UTC−5).

> Es un pronóstico experimental y no reemplaza los avisos oficiales de SENAMHI. La
> [versión original](https://github.com/rcrafa179/wrf-anio-nuevo-2027/tree/48a566b) es del 31/12/2026 a las
> 22:05 HL, con el periodo ya en curso, y sus cifras no se han modificado después.
>
> **Actualización del 01/01/2027:** se añade la
> [verificación con datos de SENAMHI](#actualización-del-01012027-verificación-con-senamhi).

## Resultados del pronóstico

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

![Animación de la lluvia hora a hora](figuras/precipitacion.gif)

La lluvia no llega desde fuera: nace sobre la cordillera. Aparece dispersa hacia las 10:00, se
organiza entre las 14:00 y las 18:00 en una banda paralela a los Andes, avanza un poco hacia el oeste sin
alcanzar la costa y se deshace desde las 19:00. De madrugada queda un resto débil al norte. Cada
cuadro es la lluvia de una hora, sin interpolar.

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

## Limitaciones del pronóstico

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

## Actualización del 01/01/2027: verificación con SENAMHI

Esta sección se añadió después del pronóstico y no cambia ninguna de sus cifras.

**En resumen:** WRF acierta la lluvia de la tarde en la sierra alta, pero en la costa queda 1,0 °C
frío y da más del doble del viento medido. La medianoche real fue más cálida que la pronosticada:
26,2 °C de media en 11 estaciones, frente a 25,0 °C en WRF. El modelo tampoco dio la llovizna de
madrugada medida en Villa María del Triunfo.

Información del [Observatorio de SENAMHI](https://observatorio.senamhi.gob.pe). Las lecturas de las
estaciones se consultaron el 01/01/2027 a las 08:41 HL; los pronósticos por zona y los avisos, el
31/12/2026 a las 22:10 HL. Hay dos comparaciones distintas:
con lo **medido** en sus estaciones, que indica si WRF acertó, y con lo **pronosticado** por
SENAMHI, que solo indica si ambos coinciden.

### Con las estaciones

Lecturas horarias de 18 estaciones automáticas dentro de d03, de las 08:00 del 31/12 a las 07:00
del 01/01. A cuatro estaciones les faltan entre una y tres horas, y a San Borja, cinco de viento.

![Temperatura de WRF y estaciones](figuras/08_senamhi_temperatura.png)
![Lluvia de WRF y estaciones](figuras/09_senamhi_lluvia.png)

| Variable | Zona | Resultado |
|---|---|---|
| Temperatura | Costa y valle bajo (11 estaciones) | WRF 1,0 °C más frío de media: 0,9 °C de 08:00 a 18:00, 1,2 °C de 19:00 a 23:00 y 0,9 °C de 00:00 a 07:00 |
| Temperatura | Sierra (2 estaciones) | Error absoluto medio de 1,2 °C; WRF no reproduce la máxima de la mañana |
| Viento | Costa y valle bajo (11 estaciones) | WRF 3,1 m/s, estaciones 1,4 m/s; de madrugada, 2,2 y 0,9 m/s |
| Lluvia | Costa y valle bajo (10 estaciones) | Nueve estaciones sin lluvia; Villa María del Triunfo, 2,3 mm desde las 23:00. WRF no pasa de 0,2 mm en ninguna |
| Lluvia | San Mateo de Otao (3506 m) | WRF 11,8 mm, estación 18,8 mm; **ambos con el pico a las 17:00** |
| Lluvia | Santiago de Tuna (2926 m) | WRF 16,2 mm desde la mañana, estación 7,8 mm desde las 18:00 |
| Lluvia | Santa Eulalia y Chosica (unos 900 m) | WRF nada, estaciones 3,2 y 1,7 mm al anochecer |

Medianoche y madrugada en la costa y el valle bajo:

| Estación | Altitud (m) | Medianoche: estación (°C) | WRF (°C) | Mínima de madrugada: estación (°C) | WRF (°C) |
|---|--:|--:|--:|--:|--:|
| San Martín de Porres | 56 | 27,4 | 25,5 | 26,7 | 25,3 |
| Las Palmas | 74 | 26,3 | 25,1 | 26,1 | 24,8 |
| Campo de Marte | 117 | 26,6 | 24,9 | 26,0 | 24,6 |
| San Borja | 128 | 26,2 | 24,8 | 25,2 | 24,6 |
| Carabayllo | 179 | 27,4 | 25,0 | 25,4 | 24,6 |
| Puente Piedra | 180 | 27,5 | 25,3 | 25,9 | 24,9 |
| San Juan de Lurigancho | 240 | 26,0 | 24,7 | 24,3 | 24,3 |
| Von Humboldt | 247 | 25,5 | 25,6 | 25,0 | 24,8 |
| Santa Anita | 253 | 25,0 | 24,8 | 24,5 | 24,1 |
| Ceres | 339 | 25,5 | 25,3 | 24,5 | 24,3 |
| Ñaña | 553 | 24,6 | 24,2 | 23,4 | 23,1 |
| **Media** | | **26,2** | **25,0** | **25,2** | **24,5** |

- **Medianoche:** WRF queda de media 1,2 °C por debajo de lo medido y es más frío en 10 de las 11 estaciones. La
  diferencia es de 1,2 a 2,4 °C por debajo de 200 m; entre 240 y 560 m no pasa de 0,4 °C,
  salvo en San Juan de Lurigancho (1,3 °C).
- **Mínimas de madrugada:** el error baja a 0,7 °C de media.
- **Máximas:** las estaciones de la costa llegaron a entre 30,3 y 33,6 °C; en esos puntos WRF da de
  29,0 a 31,2 °C.
- **Lluvia:** el modelo capta la convección de la tarde, pero no que descienda por el valle del Rímac
  hasta Chosica. Tampoco da la llovizna de Villa María del Triunfo (272 m), de hasta 0,5 mm por hora
  entre las 23:00 y las 07:00. Ninguna otra estación midió lluvia de madrugada.
- **Frío en la costa:** la falta de un esquema urbano es coherente con el sesgo nocturno, pero no basta
  como explicación, porque de día el sesgo es parecido.
- **Viento:** el exceso es coherente con la falta de un esquema urbano. También puede influir la
  ubicación de los sensores, que no siempre miden a 10 m en campo abierto.

### Con los pronósticos por zona

| Zona | T máx 31/12: SENAMHI | WRF | T mín 01/01: SENAMHI | WRF | Condición según SENAMHI, 31/12 | Lluvia WRF, 31/12 (mm) |
|---|--:|--:|--:|--:|---|--:|
| Lima Oeste / Callao | 32 | 29,4 | 26 | 24,9 | Llovizna ligera | 0,0 |
| Lima Este | 31 | 30,2 | 24 | 24,4 | Lluvia ligera | 0,0 |
| Chosica | 29 | 28,3 | 22 | 21,1 | Lluvia ligera por la tarde | 0,0 |
| Canta | 20 | 17,2 | 7 | 12,2 | Chubascos ligeros por la tarde | 9,0 |
| Matucana* | 24 | 16,7 | 12 | 11,1 | Chubascos ligeros por la tarde | 2,3 |
| Huarochirí | 22 | 15,6 | 8 | 9,3 | Chubascos ligeros por la tarde | 0,3 |
| Casapalca* | 17 | 9,7 | 5 | 1,4 | Chubascos ligeros por la tarde | 21,7 |

Las cuatro últimas zonas usan d02 (3 km). \* El terreno del modelo está unos 400 m por encima de la
estación, lo que explica cerca de 2,5 °C de la diferencia.

### Con los avisos vigentes

| Aviso de SENAMHI | Qué prevé para el 31/12 | WRF |
|---|---|---|
| [N.° 545](https://observatorio.senamhi.gob.pe/avisos/avisos-meteorologicos/29524), precipitaciones | 5 a 30 mm/día en la sierra centro | **Coincide en lo general.** Por encima de 2500 m, mediana de 8 mm en d02 y 15 mm en d03. El 21 % del área de d03 supera 30 mm |
| [N.° 546](https://observatorio.senamhi.gob.pe/avisos/avisos-meteorologicos/29525), calor diurno | Máximas de 25 a 32 °C en la costa centro | **Coincide**, en la parte media y alta del rango |
| [N.° 547](https://observatorio.senamhi.gob.pe/avisos/avisos-meteorologicos/29526), calor nocturno | Mínimas de 20 a 26 °C en la costa centro | **Coincide**, con mínimas de 24,5 a 25,6 °C |

Los avisos también mencionan ráfagas de 40 a 45 km/h. No se pueden comparar porque la corrida no
guardó ráfagas.

### Límites de la verificación

Cubre un solo periodo de 24 h, con datos que SENAMHI publica sin control de calidad y algunas horas
faltantes. Solo dos estaciones miden temperatura en la sierra, y Santiago de Tuna está en el margen
del dominio.

## Reproducir

```bash
pip install -r requirements.txt
python analisis_wrf.py --dir ~/Z_WRF/test/em_real
python gif_precipitacion.py --dir ~/Z_WRF/test/em_real
python descargar_senamhi.py
python comparar_senamhi.py --dir ~/Z_WRF/test/em_real
```

Con `--dir` se indica la carpeta de los `wrfout_d0*`. Estos archivos (unos 4,7 GB) no están en el
repositorio por su tamaño.

| Ruta | Contenido |
|---|---|
| `analisis_wrf.py` | Lectura, controles, tablas y figuras |
| `gif_precipitacion.py` | Animación de la lluvia |
| `descargar_senamhi.py`, `comparar_senamhi.py` | Lecturas de SENAMHI y comparación |
| `datos/senamhi_*.csv` | Lecturas de estaciones y pronósticos por zona, de SENAMHI |
| `datos/comparacion_*.csv` | WRF frente a estaciones y pronósticos |
| `datos/localidades_resumen.csv` | Extremos y valores a medianoche por localidad |
| `datos/localidades_horario.csv` | Serie horaria por localidad |
| `datos/zonas_horario_d03.csv` | Medias horarias de mar, costa y sierra |
| `datos/precipitacion_por_altitud.csv` | Lluvia por franja de altitud |
| `datos/resumen_dominios.json` | Extremos de cada dominio |

**Definiciones.** Costa: tierra por debajo de 300 m. Sierra: tierra desde 1500 m. Precipitación:
`RAINC + RAINNC + RAINSH`, última salida menos la primera. Viento: U10 y V10 rotados a norte
verdadero.

## Licencia

[MIT](LICENSE) para el código, las figuras y los resultados de WRF. Las lecturas, los pronósticos y los avisos
de SENAMHI pertenecen a SENAMHI y no están cubiertos por esta licencia.
