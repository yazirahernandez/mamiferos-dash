# 3. Manipulación y arquitectura de datos

## 3.1 Fuente

| Atributo | Valor |
|----------|-------|
| Origen | CONABIO, Sistema Nacional de Información sobre Biodiversidad (SNIB) |
| Archivo | `mamiferos.20260301.sqlite.zip` (373 MB comprimido, 4.2 GB descomprimido) |
| Contenido del zip | `mamiferos.sqlite` (todos los registros, 2.07 GB), 9 bases por zona UTM / Centroamérica / EUA, metadatos XML/HTML, licencias CSV |
| Formato | SQLite con extensión **SpatiaLite** (tabla `mamiferos` + tablas de geometría) |
| Tabla usada | `mamiferos`: **1,000,085 filas × 99 columnas** |
| Granularidad | 1 fila = 1 registro (ejemplar de colección, observación, foto de cámara trampa o cita de literatura) |

Solo se usa `mamiferos.sqlite`; los archivos por zona UTM son subconjuntos del mismo
contenido y no aportan columnas nuevas.

## 3.2 Hallazgos del perfilado (decisiones derivadas)

| Hallazgo | Evidencia | Decisión |
|----------|-----------|----------|
| La base incluye registros de **otros países** (Colombia 163 k, Bahamas 59 k, Costa Rica 36 k…) | `paismapa` | Filtrar `paismapa = 'MEXICO'` |
| Las tablas virtuales de SpatiaLite fallan sin la extensión (`no such module: VirtualSpatialIndex`) | Error al contar filas | El ETL elige la tabla por la presencia de `especievalida` e ignora las que fallan |
| No todo es museo: `PreservedSpecimen` 52 %, `HumanObservation` 30 %, `MachineObservation` 12 %, fósiles 1.7 % | `procedenciaejemplar` | Se crea la dimensión **tipo de registro**; se excluyen fósiles |
| 7.5 % de filas sin especie válida y 2.9 % sin clase | `especievalida`, `clasevalida` | Solo registros identificados a especie (binomio) |
| Hay subespecies en `especievalida` | p. ej. "Sorex veraepacis mutabilis" | Se recorta a las dos primeras palabras |
| La NOM-059 trae notas largas | "Amenazada (A) (Publicado en NOM-059… como Lontra longicaudis…)" | Normalización por palabra clave a 5 categorías |
| UICN igual | "Preocupación menor (LC) (En IUCN Red List 2025-1 como…)" | Se extrae el código entre paréntesis (LC, VU, EN…) |
| Años imposibles (mín. 1520) y 8.7 % vacíos | `aniocolecta` | Rango válido 1800–2026; fuera de rango → nulo (se conservan para mapa y taxonomía) |
| Estados con nombres oficiales largos | "VERACRUZ DE IGNACIO DE LA LLAVE", "COAHUILA DE ZARAGOZA" | Diccionario de normalización hacia los nombres del GeoJSON |
| Registros en México sin estado | 39,286 (sobre todo marinos: ballenas, delfines) | Se conservan (cuentan en KPI, taxonomía, tiempo), no aparecen en el mapa |
| Nombres comunes múltiples | "babisuri, cacomixtle, cacomixtle norteño, …" | Se elige el primero compuesto (más específico) |
| Al agrupar subespecies, 46 especies quedan con varias categorías NOM-059 y 91 con endemismo distinto | p. ej. *Bassariscus astutus*: subespecies de isla Amenazadas | Riesgo = la categoría más grave + marca `riesgo_parcial`; endemismo = el valor del registro a nivel especie (ver bitácora de uso de IA) |

## 3.3 Pipeline ETL (`etl/build_dataset.py`)

```
mamiferos.20260301.sqlite.zip
        │  1. Extract   descomprime solo mamiferos.sqlite → data/raw/ (ignorado por git)
        ▼
mamiferos.sqlite (SpatiaLite, 1,000,085 × 99)
        │  2. Inspect   detecta tabla y mapea 15 columnas lógicas (diccionario ALIAS)
        │               SELECT solo de esas 15 columnas (no se cargan 99)
        ▼
DataFrame crudo (1,000,085 × 15)
        │  3. Transform clase = Mammalia · país = México · sin fósiles · binomio
        │               estado ↔ GeoJSON · año 1800–2026 · NOM-059 · endemismo · UICN
        │               nombre común · tipo de registro · consolidación por especie
        ▼
data/processed/ejemplares.parquet   (587,906 × 12, zstd, 2.9 MB)
data/processed/perfil_calidad.json  (conteos de cada filtro y resumen)
```

### Embudo de filas

| Paso | Filas | Descartadas |
|------|------:|------------:|
| Fuente | 1,000,085 | — |
| Clase Mammalia y país México | 619,441 | 380,644 |
| Sin fósiles | 613,010 | 6,431 |
| Identificados a especie → **final** | **587,906** | 25,104 |

Del final: 39,286 filas sin estado (no van al mapa) y 46,958 sin año válido (no van a la línea
del tiempo), pero sí cuentan en el resto.

## 3.4 Modelo de datos del panel

Tabla única, desnormalizada (*one big table*). Las estadísticas por especie (primer/último registro, fantasma) no se guardan: se calculan en vivo sobre la selección. Con menos de 600 k filas y tipos `category`
ocupa ~11 MB en memoria; no justifica un esquema en estrella ni una base de datos en servidor.

| Columna | Tipo | Descripción | Origen |
|---------|------|-------------|--------|
| `orden`, `familia`, `genero`, `especie` | category | Taxonomía válida | `ordenvalido`, `familiavalida`, `generovalido`, `especievalida` |
| `nombre_comun` | category | Nombre común principal | `nombrecomun` |
| `estado` | category (nulo = mar / sin dato) | Entidad federativa normalizada | `estadomapa` |
| `anio` | Int16 (nulo) | Año de colecta u observación | `aniocolecta` |
| `tipo_registro` | category | Colección científica · Cita en literatura · Fototrampeo y sensores · Observación directa · Sin dato | `procedenciaejemplar` |
| `riesgo` | category | Sin categoría · Protección especial · Amenazada · En peligro · Prob. extinta | `nom059` |
| `endemica` | bool | Especie endémica de México | `endemismo` |
| `iucn` | category | Código Lista Roja (LC…CR, DD, NE) | `iucn` |
| `institucion` | category | Institución que aporta el registro | `institucion` |

### Cifras de control (verificadas contra `perfil_calidad.json`)

- 684 especies, 232 géneros, 54 familias, 13 órdenes.
- 201 especies endémicas (29 %). 236 especies en la NOM-059 (35 %): 97 Pr, 84 A, 48 P, 7 E; en 46 de ellas la categoría aplica solo a algunas poblaciones o subespecies (`riesgo_parcial`).
- Especies por orden: Rodentia 280, Chiroptera 185, Carnivora 51, Soricomorpha 50, Cetacea 40…
- Registros por tipo: colección 346,865 · observación directa 195,491 · literatura 36,556 ·
  fototrampeo 6,742.

> Nota: 684 es el número de especies **con registros en el SNIB** para México, no la lista
> oficial de mamíferos del país (≈ 560–570). La diferencia viene de cambios taxonómicos,
> especies marinas de paso y registros dudosos (41 especies tienen ≤ 2 registros). Se
> documenta como limitación en la memoria.

## 3.5 Arquitectura de la aplicación

```
                ┌──────────────────────── navegador ─────────────────────────┐
                │  layout.py: 5 capítulos · dcc.Store("filtros") · chips      │
                └──────────────┬──────────────────────────────▲──────────────┘
         clic / arrastre / radio│                              │ figuras, KPI, textos, ficha
                ┌──────────────▼──────────────┐  ┌─────────────┴──────────────┐
                │ callbacks.actualizar_filtros│─►│ callbacks.renderizar       │
                │  (estado único de filtros)  │  │  1 callback → 16 salidas   │
                └─────────────────────────────┘  └─────────────┬──────────────┘
                                                               │
                         ┌─────────────────────────────────────▼─────┐
                         │ data.py  aplicar_filtros(excluir=…)        │
                         │          agregaciones (groupby)            │
                         └───────────────┬────────────────────────────┘
                                         │ DataFrame en memoria (lru_cache)
                         ┌───────────────▼────────────────┐   ┌────────────────────┐
                         │ data/processed/ejemplares.parquet│   │ figures.py + theme │
                         └──────────────────────────────────┘   └────────────────────┘
```

| Archivo | Responsabilidad |
|---------|-----------------|
| `app.py` | Crea la app Dash, expone `server` para gunicorn |
| `src/theme.py` | Paleta, tipografías, plantilla Plotly "nocturno" |
| `src/data.py` | Carga del parquet, filtrado cruzado, estadísticas por especie (`stats_especies`: primer/último registro, fantasma), agregaciones |
| `src/figures.py` | Una función por gráfico: mapa hexagonal, waffle, cielo, línea del tiempo, mini gráficos de la carta |
| `src/layout.py` | Estructura narrativa y componentes |
| `src/callbacks.py` | Estado de filtros, juego de adivinar, renderizado; mosaicos, carteles, carta y textos dinámicos |
| `assets/style.css` | Estilos (Dash lo carga automáticamente) |
| `assets/linterna.js` | Efecto linterna del encabezado (variables CSS con la posición del cursor) |

### Patrón de interactividad: filtrado cruzado con estado único

1. Todos los eventos entran a **un solo callback** (`actualizar_filtros`) que actualiza un
   diccionario en `dcc.Store("filtros")`, la única fuente de verdad:

   | Gesto del usuario | Dimensión |
   |-------------------|-----------|
   | Tocar un mosaico de grupo | `orden` |
   | Tocar un hexágono o elegir «¿De dónde eres?» | `estado` |
   | Tocar un botón de categoría NOM-059 | `riesgo` |
   | Arrastrar una caja en el cielo de especies | `cielo` → conjunto de especies |
   | Arrastrar sobre la línea del tiempo | `anio` |
   | Píldoras de tipo de registro | `tipo` |
   | Tocar un cuadro del waffle, una estrella o un cartel | `especie` (abre la carta) |
   | Chips × / Reiniciar / cerrar carta | quitar filtros |

2. Un segundo callback (`renderizar`) lee ese estado y recalcula **todo**: 5 figuras, mosaicos,
   botones de riesgo con conteos, 4 KPI, 5 textos "dato clave", carteles y carta. Cada vista se
   filtra por todas las dimensiones **excepto la suya** (`excluir=`), para no perder contexto.
3. **Estadísticas por especie sobre los datos filtrados.** `stats_especies()` calcula primer y
   último registro, número de estados y la marca de *fantasma* **dentro de la selección**: si se
   filtra Yucatán aparecen los fantasmas locales de Yucatán.
4. **Filtro derivado del cielo.** La caja del cielo se guarda como coordenadas
   (`[año0, año1, log0, log1]`); `especies_en_cielo()` la traduce a un conjunto de especies que
   se aplica al resto de vistas. Se calcula una sola vez por renderizado.
5. La especie seleccionada **no filtra**: abre la carta y se resalta en cada vista.
6. Tras cada clic se limpia `clickData` (permite volver a tocar para soltar) y las selecciones por
   arrastre se redibujan desde el estado (`layout.selections`), así sobreviven a los redibujados y
   desaparecen al quitar el chip.

Rendimiento medido: el renderizado completo tarda unos 0.3 s sin filtros y menos con filtros
(587 k filas, 1 núcleo).
