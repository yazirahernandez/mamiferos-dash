 # 4. Memoria del proyecto: análisis retrospectivo

Aquí voy anotando las decisiones que tomé mientras armaba el panel, qué cosas descarté, qué sí funcionó, qué se atoró en el camino y qué cambiaría si lo volviera a hacer.

## 4.1 Resumen de cómo avanzó el proyecto

1. **Empezar sin el archivo real.** Primero definí el escenario, el público y la historia, y armé una base del panel con un *esquema normalizado* usando datos sintéticos para avanzar mientras llegaba lo demás.
2. **Cuando llegó el dataset.** Al revisar los datos me topé con tres cosas que no esperaba: (a) venía en SpatiaLite y algunas tablas virtuales daban problema al leerlas con `sqlite3` normal; (b) el 37 % de los registros eran de otros países; (c) casi la mitad de los registros en México **no eran ejemplares de museo**, sino observaciones y fotos.
3. **Mover el guion por lo que salió en los datos.** Ese tercer hallazgo cambió el rumbo de una de las secciones: pasé de enfocarlo solo en "¿Cuándo los hemos buscado?" a "¿Cómo los hemos conocido?", dándole peso al tipo de registro. Fue lo que mejor conectó los datos con el cierre de participar.
4. **Probar interacciones de forma automática.** Corrí pruebas con navegador sin interfaz para checar clics en el mapa, clics en el ranking, arrastre sobre el tiempo, borrar chips y reiniciar filtros.
5. **Preparar el despliegue.** Dejé listo gunicorn, Render y Docker para subirlo en línea.
6. **El giro de la iteración 2.** La primera versión cumplía lo básico, pero se veía como cualquier tablero típico (sunburst, mapa coroplético, barras y ranking). Después del *feedback* de buscar algo que destacara más, replanteé todo alrededor de un dato bien llamativo: **75 especies sin registros recientes desde antes de 1990**. Cambié las vistas por formatos menos comunes y metí dinámicas pensadas para estudiantes.

## 4.2 Decisiones y por qué las tomé

### Datos

| Qué decidí | Qué otras opciones vi | Por qué lo elegí así |
|------------|----------------------|---------------------|
| Generar un **parquet** previo con tipos `category` | Leer el SQLite cada vez que arranque la app; usar un servidor como PostgreSQL | El SQLite pesa 2 GB y no cabe en un plan gratuito; el parquet queda en unos 2.9 MB y carga rápido (< 1 s). Levantar una BD en servidor solo sumaba complejidad sin dar ventaja aquí |
| Traer solo 15 de las 99 columnas en el `SELECT` | Cargar todas las columnas y filtrar después | Ahorra memoria y hace más rápido el proceso de datos |
| Usar un diccionario `ALIAS` para los nombres de columna | Dejar fijos los nombres originales | Lo armé antes de ver el esquema final y además sirve si en otro corte del SNIB cambian algún nombre |
| Riesgo = categoría más grave entre subespecies (más bandera `riesgo_parcial`); endemismo a nivel especie; UICN = moda | Usar la moda en todo (como en la primera versión) | Con la moda se perdían subespecies protegidas (por ejemplo cacomixtles de isla) y salían marcadas como endémicas especies que no lo son (como *Neotoma ferruginea*) |
| Quitar fósiles, pero dejar registros sin estado o sin año | Borrar cualquier fila que tenga algún dato vacío | Los fósiles no son fauna actual; borrar filas sin estado dejaría fuera a mamíferos marinos |
| Sumar el tipo de registro como dimensión propia | Dejar fuera `procedenciaejemplar` | Era el dato más revelador y el que mejor justifica invitar a la gente a registrar |

### Visualización (iteración 2)

| Qué decidí | Qué reemplazó de la iteración 1 | Por qué |
|------------|-----------------------------------|---------|
| **Enfoque "SE BUSCA"** con especies sin registro reciente (< 1990) | "Los mamíferos que no ves" sin un conflicto central | Tener un misterio con datos reales le da más hilo a la historia y un cierre concreto. El año de corte quedó como parámetro (`UMBRAL_FANTASMA`) |
| **Linterna + minijuego de adivinar** arriba | Encabezado fijo sin interacción | Engancha desde el inicio: cuando adivinas o apuestas algo, pones más atención a lo que sigue |
| **Selector «¿De dónde eres?»** | — | Hace la historia más cercana; permite ver qué pasa en el estado de quien entra |
| **Mosaicos por grupo** con emoji y nombre común | *Sunburst* de orden → familia | Nadie ubica rápido qué es *Chiroptera*, pero "🦇 Murciélagos" sí. En celular también es más cómodo tocar mosaicos grandes, aunque se pierda el nivel de familia |
| **Cartograma hexagonal** | Mapa coroplético | En un mapa normal Chihuahua se come visualmente a estados chicos como Tlaxcala o CDMX; con hexágonos todos pesan parejo y no dependo de servicios externos de mapas |
| ***Waffle*** (1 cuadro = 1 especie) | Barras horizontales de riesgo | Ver cuadritos uno por uno transmite mejor el volumen y permite tocar cada cuadro para abrir la carta de esa especie |
| **Cielo de especies** (dispersión tipo constelación) | Ranking de especies | Permite ver las 684 especies juntas cruzando último año, cantidad de registros, estados, riesgo y endemismo, además de seleccionar una zona con caja |
| **Carteles SE BUSCA** | — | Convierte el dato en algo visual y cercano a la invitación a buscarlas |
| **Carta coleccionable** con rareza (Legendaria ≤ 10 registros, Épica ≤ 50, Rara ≤ 300, Común) | Ficha técnica normal | Usa un lenguaje de juego conocido y resume los datos clave de la especie de un vistazo |

Cosas que acepté sabiendo el riesgo: el cielo de especies no es una gráfica cotidiana y ocupa una breve explicación al entrar; los emojis pueden verse distinto según el dispositivo; y "sin registro reciente" no significa "extinta" (eso lo aclaro en el capítulo 6 y al pie).

### Diseño

- **Estilo oscuro con acento ámbar:** lo pensé como la idea de ver en la noche o descubrir siluetas en la oscuridad, que va con que muchos mamíferos son nocturnos. Dejé el ámbar para lo importante (selecciones, números clave y observaciones directas), porque la idea es que la persona que explora sea parte del cierre.
- **Pruebas de color para daltonismo:** revisé las paletas categóricas (órdenes y tipos de registro) simulando deuteranopía, protanopía y tritanopía, buscando ΔE ≥ 11 entre pares cercanos y buen contraste sobre el fondo. La primera propuesta no pasó bien (algunos tonos se confundían o quedaban muy claros) y tuve que ajustarla.
- **Escalas de color:** tono único (de fondo oscuro a ámbar) en el cartograma y escala ordenada para el nivel de riesgo.
- **Morado (#A08BE0)** reservado para lo relacionado con especies sin registros recientes (zona del cielo, indicador y etiqueta en la carta).
- **Carteles tipo papel viejo con *Special Elite*** como contraste claro para el llamado final.
- **Tipografías:** *Fraunces* para títulos/números con más personalidad e *Inter* para leer datos y textos corridos con claridad.
- **Una sola columna con *scroll*** en lugar de meter mil cajas amontonadas, dejando arriba fija la barra de "Tu exploración" para no perder de vista los filtros activos.

### Código y arquitectura

- **Un solo estado de filtros** en `dcc.Store` y pocos *callbacks* bien repartidos en vez de un *callback* por cada gráfica, para evitar enredos y poder sumar filtros sin reescribir todo (así metí el tipo de registro bastante rápido).
- **Exclusión por vista (`excluir=`)** al filtrar para que cada gráfica conserve su contexto cuando corresponde.
- **Capas separadas** (`data` → `figures` → `layout`/`callbacks`) y variables de estilo en `theme.py` para poder ajustar cosas rápido sin andar buscando por todo el proyecto.

## 4.3 Lo que falló o costó trabajo y cómo lo resolví

| Problema | Por qué pasó | Cómo lo solucioné |
|----------|--------------|------------------|
| No podía descargar el dataset directo desde el entorno | Restricción de red | Avancé con datos sintéticos con el mismo esquema y luego integré el archivo real |
| Error `no such module: VirtualSpatialIndex` al contar filas | Tablas virtuales de SpatiaLite | Hice que el ETL seleccione la tabla según columnas esperadas y salte las que fallen |
| En la iteración 1 el mapa salía vacío | `go.Choropleth` pedía recursos externos bloqueados, y `go.Choroplethmap` no se repintaba bien al filtrar | En la iteración 2 cambié a un cartograma hexagonal dibujado directo con geometría propia |
| La carta lateral tapaba el botón de Reiniciar | Contenedor fijo a todo lo alto | Ajusté `pointer-events: none` en el contenedor y moví el botón de Reiniciar a la izquierda |
| El cartograma hexagonal se amontonaba en celular | Altura fija en la gráfica | Pasé el control de altura y tamaño de etiquetas a CSS con *media query* |
| El selector de Dash 4 se veía claro sobre fondo oscuro | Variables CSS propias de Dash 4 | Sobrescribí los *tokens* `--Dash-*` en `style.css` |
| La selección de años se limpiaba sola al redibujar | Plotly emitía selección vacía al actualizar | Dibujo la selección desde el estado de filtros (`layout.selections`) manteniendo `uirevision` |
| Volver a tocar el mismo estado no disparaba acción | `clickData` no cambiaba si era el mismo punto | Limpio `clickData` desde el *callback* después de procesar el clic |
| Porcentajes raros como "3253 %" | Se multiplicó/convirtió dos veces a porcentaje | Ajusté el formato `:.0f%` sobre valores ya en escala de 0 a 100 |
| Nombres como "Ardilla de nuevo león" | `str.capitalize()` ponía en minúscula lo demás | Dejé en mayúscula solo la primera letra de la cadena |

## 4.4 Qué salió bien

- Armar el esquema de datos antes de tener el archivo final me dejó avanzar en paralelo y adaptar el ETL sin tanto drama.
- Encontrar el cambio entre colectas de museo y observaciones/fotos le dio mucho más sentido a la historia y al cierre.
- Mantener el estado de filtros centralizado hizo que agregar dimensiones y probar cambios fuera bastante más limpio.

## 4.5 Limitaciones que tengo presentes

- **684 especies** registradas en el archivo no es lo mismo que la lista oficial de mamíferos de México (alrededor de 560–570): hay cambios taxonómicos, registros marinos ocasionales y posibles identificaciones dudosas (por ejemplo 41 especies con 2 registros o menos). Por eso lo manejo como "especies registradas".
- Los números reflejan **cuánto se ha registrado**, no cuánta población real hay de un animal en un lugar. Lo aclaro al pie.
- Las observaciones ciudadanas suelen concentrarse más en especies grandes, fáciles de ver o urbanas (como ballena jorobada o ardilla arborícola).
- Que una especie aparezca sin registros recientes no siempre significa que desapareció; a veces pasa por **cambios de nombre científico** (por ejemplo *Nasua nasua* vs. *Nasua narica*). Nunca lo presento como "extinta".
- Registros marinos sin estado asignado no entran en la vista geográfica por estado.
- Todavía no lo probé con personas reales del público objetivo; falta ese paso.

## 4.6 Qué haría después o distinto

1. Probarlo con al menos 5 estudiantes o visitantes reales y ver si entienden y cumplen los objetivos de la sección 2.3.
2. Agregar una vista de **sinonimia taxonómica** para distinguir mejor entre cambios de nombre y especies realmente sin registros recientes.
3. Incorporar **vegetación** (`usvserieVII`) y **áreas naturales protegidas** (`anp`) para ver qué tanto están cubiertos sus hábitats.
4. Usar directamente la tabla oficial vigente de la NOM-059 en vez de depender de agregaciones previas.
5. Si el volumen creciera mucho más, precalcular agregados para acelerar aún más los filtros.
6. Guardar el estado de los filtros en la URL para poder compartir una vista específica por enlace.
