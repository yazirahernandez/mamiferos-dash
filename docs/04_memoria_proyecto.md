# 4. Memoria del proyecto: análisis retrospectivo

Registro de las decisiones tomadas durante el desarrollo, qué alternativas se descartaron,
qué salió bien, qué no y qué se haría distinto.

## 4.1 Cronología resumida

1. **Arranque sin datos.** Se definieron escenario, público y guion narrativo, y se construyó
   el panel completo contra un *esquema normalizado* con datos sintéticos de prueba, antes de
   tener el archivo real.
2. **Llegada del dataset.** El perfilado reveló tres sorpresas: (a) la base es SpatiaLite y
   algunas tablas virtuales no se pueden leer con `sqlite3` estándar; (b) el 37 % de los
   registros son de otros países; (c) casi la mitad de los registros de México **no son
   ejemplares de museo** sino observaciones y fotos.
3. **Ajuste del guion.** La sorpresa (c) cambió el capítulo 3: de "¿Cuándo los hemos buscado?"
   a "¿Cómo los hemos conocido?", con el tipo de registro como protagonista. Es el giro
   narrativo más fuerte del panel y conecta directo con el llamado a la acción.
4. **Pruebas automatizadas de interacción** con un navegador sin interfaz (clic en el mapa,
   clic en el ranking, arrastre en la línea del tiempo, quitar chips, reiniciar).
5. **Preparación del despliegue** (gunicorn + Render / Docker).
6. **Rediseño (iteración 2).** La primera versión cumplía los requisitos pero se veía como un
   tablero convencional (sunburst, mapa coroplético, barras, ranking). Tras la retroalimentación
   ("no lo típico, que destaque") se replanteó el concepto alrededor de un hallazgo propio del
   dato: **75 especies sin registro desde antes de 1990**. Se reemplazaron todas las vistas por
   formas menos habituales y se añadieron mecánicas de juego pensadas para el público joven.

## 4.2 Decisiones clave y su justificación

### Datos

| Decisión | Alternativas consideradas | Por qué |
|----------|---------------------------|---------|
| ETL previo a **parquet** con tipos `category` | Leer el SQLite en cada arranque; usar una base en servidor (PostgreSQL) | El SQLite pesa 2 GB y no cabe en un plan gratuito; el parquet pesa 2.9 MB y carga en < 1 s. Una base en servidor añade costo y complejidad sin beneficio a este volumen |
| `SELECT` de 15 de 99 columnas | Cargar todo y luego recortar | Menos memoria y menos tiempo de ETL |
| Diccionario `ALIAS` para mapear columnas | Nombres de columna fijos | Se escribió antes de conocer el esquema; además protege ante cambios de nombre en futuros cortes del SNIB |
| Riesgo = categoría más grave entre sus subespecies (+ marca `riesgo_parcial`); endemismo = valor del registro a nivel especie; UICN = moda | La moda para todo (versión anterior) | La moda escondía subespecies protegidas (p. ej. cacomixtles de isla) y marcaba endémicas especies que no lo son (p. ej. *Neotoma ferruginea*) |
| Excluir fósiles, conservar registros sin estado o sin año | Eliminar toda fila incompleta | Los fósiles no son fauna actual. Eliminar filas sin estado borraría a los mamíferos marinos de toda la historia |
| Tipo de registro como dimensión nueva | Ignorar `procedenciaejemplar` | Era el hallazgo más interesante del dato y el que mejor sostiene el llamado a la acción |

### Visualización (iteración 2)

| Decisión | Sustituye a (iteración 1) | Por qué |
|----------|---------------------------|---------|
| **Concepto "SE BUSCA"** con especies fantasma (último registro < 1990) | "Los mamíferos que no ves" sin conflicto central | Un misterio con datos reales da tensión narrativa y un llamado a la acción concreto. El umbral es un parámetro (`UMBRAL_FANTASMA`) |
| **Linterna + juego de adivinar** en el encabezado | Encabezado estático | Compromete al usuario antes de ver datos (efecto de predicción: lo que se adivina se recuerda) |
| **«¿De dónde eres?»** | — | Personaliza toda la historia; el texto del capítulo 2 habla de "tus" fantasmas locales |
| **Mosaicos de grupos** con emoji y nombres comunes | Sunburst orden → familia | El público no sabe qué es *Chiroptera*; "🦇 Murciélagos" sí. Los mosaicos son botones grandes, cómodos en móvil. Se pierde el nivel familia a cambio de claridad |
| **Cartograma hexagonal** | Mapa coroplético | Todos los estados pesan lo mismo visualmente (en el coroplético Chihuahua dominaba y Tlaxcala o CDMX casi no se veían). Más original y sin dependencias de mapas |
| **Waffle** (1 cuadro = 1 especie) | Barras horizontales de riesgo | Ver 236 cuadros de colores impacta más que una barra; cada cuadro es tocable y abre la carta de esa especie |
| **Cielo de especies** (constelación) | Ranking de especies | Muestra las 684 especies a la vez con 5 variables (último año, registros, estados, riesgo, endemismo). La metáfora del cielo nocturno refuerza el concepto. Permite seleccionar una región con caja |
| **Carteles SE BUSCA** | — | Traducen el hallazgo en "personajes" y en acción |
| **Carta coleccionable** con rareza (Legendaria ≤ 10 registros, Épica ≤ 50, Rara ≤ 300, Común) | Ficha de especie | Lenguaje de juego que el público conoce; los "atributos" resumen la especie de un vistazo |

Riesgos aceptados: el cielo es una forma poco común y requiere una línea de explicación (está en
la entrada del capítulo); los emojis pueden verse distintos entre sistemas operativos; "fantasma"
no significa "extinta" (se aclara en el capítulo 6 y en el pie de página).

### Diseño

- **Paleta "nocturna"** (fondo azul noche, acento ámbar): metáfora de los ojos que brillan en
  la oscuridad, coherente con el mensaje "los mamíferos que no ves" (la mayoría son nocturnos).
  El ámbar se reserva para lo que importa: selección, cifras clave y la "observación directa",
  porque la persona usuaria es la protagonista del cierre.
- **Validación de color**: las paletas categóricas (órdenes y tipos de registro) se validaron con
  un script de daltonismo (deuteranopía/protanopía/tritanopía): ΔE ≥ 11 entre pares adyacentes,
  luminosidad en banda y contraste ≥ 3:1 sobre el fondo. La primera propuesta **falló** (ámbar y
  verde demasiado claros; verde y rosa indistinguibles para deuteranopes) y se corrigió.
- Escala secuencial de un solo tono (noche → ámbar) para el mapa; escala ordinal gris → amarillo
  → naranja → rojo para la gravedad del riesgo.
- **Violeta "fantasma"** (#A08BE0, ya validado en la paleta) reservado para todo lo relacionado con
  especies sin registro reciente: zona del cielo, KPI de fantasmas, etiqueta en la carta.
- **Carteles en papel envejecido** con tipografía de máquina de escribir (*Special Elite*): el único
  elemento claro de la página, para que el llamado a la acción sea lo que más contrasta.
- **Tipografías**: *Fraunces* (serif editorial, con carácter, tipo revista de naturaleza) para
  titulares y cifras; *Inter* para lectura y datos por su legibilidad en pantalla pequeña.
- Una sola columna con desplazamiento (no un tablero en cuadrícula): para este público la
  secuencia importa más que ver todo a la vez. La barra "Tu exploración" queda fija arriba para
  no perder el contexto de filtros.

### Ingeniería

- **Estado único de filtros** en `dcc.Store` y dos callbacks (actualizar / renderizar) en vez de
  un callback por gráfico. Evita dependencias circulares entre gráficos y hace trivial agregar una
  dimensión nueva (así se agregó "tipo de registro" en minutos).
- Filtro con `excluir=` por vista (patrón *cross-filter*): cada gráfico mantiene su contexto.
- Capas separadas (`data` → `figures` → `layout`/`callbacks`) y todos los valores de diseño en
  `theme.py`, pensando en la modificación en vivo durante la presentación.

## 4.3 Problemas encontrados y cómo se resolvieron

| Problema | Causa | Solución |
|----------|-------|----------|
| No se podía descargar el dataset desde el entorno de desarrollo | Restricción de red | Se trabajó contra datos sintéticos con el esquema final; el archivo real se adjuntó después |
| `no such module: VirtualSpatialIndex` al contar filas | Tablas virtuales de SpatiaLite | El ETL elige la tabla por columnas y omite las que fallan |
| (Iteración 1) El mapa salía vacío | `go.Choropleth` descarga una topología base de `cdn.plot.ly`, bloqueado en el entorno | Se probó `go.Choroplethmap` (MapLibre), que **no repintaba** los polígonos al filtrar. En la iteración 2 el problema desapareció al cambiar a un cartograma hexagonal dibujado con geometría propia |
| La carta lateral tapaba el botón Reiniciar | Panel fijo de altura completa | `pointer-events: none` en el contenedor y botón Reiniciar movido a la izquierda |
| El mapa hexagonal se encimaba en móvil | Altura fija en Plotly | Altura definida por CSS con *media query* y etiquetas más pequeñas en pantallas angostas |
| El selector de Dash 4 se veía claro sobre fondo oscuro | Dash 4 usa variables CSS propias | Se redefinieron los *tokens* `--Dash-*` en `style.css` |
| La selección de años se borraba sola | Al redibujar, Plotly emitía una selección vacía que limpiaba el filtro | La selección se dibuja desde el estado de filtros (`layout.selections`) con `uirevision` constante |
| Al volver a hacer clic en el mismo estado no pasaba nada | `clickData` no cambia si el punto es el mismo | El callback limpia `clickData` tras cada clic |
| Porcentajes "3253 %" | Doble conversión a porcentaje | Formato `:.0f%` sobre un valor ya en 0–100 |
| "Ardilla de nuevo león" | `str.capitalize()` pone en minúscula el resto | Solo se pone en mayúscula la primera letra |

## 4.4 Qué salió bien

- Definir el esquema normalizado antes de tener los datos permitió avanzar en paralelo y
  adaptar rápido el ETL.
- El hallazgo sobre el tipo de registro dio al panel un giro narrativo real y basado en datos
  (colecta en su máximo en los 1960s; desde 2010 el 91 % de los registros son observaciones).
- La arquitectura de estado único resultó fácil de extender y de probar.

## 4.5 Limitaciones conocidas

- **684 especies** con registros no equivalen a la lista oficial de mamíferos de México
  (≈ 560–570): hay cambios taxonómicos, especies marinas ocasionales y posibles errores de
  identificación (41 especies con ≤ 2 registros). Se comunica como "especies registradas".
- Los conteos miden **esfuerzo de registro**, no abundancia: un estado con más registros no
  necesariamente tiene más animales. El pie de página lo aclara.
- El sesgo de observación ciudadana favorece especies grandes, diurnas o urbanas (la ballena
  jorobada y la ardilla arborícola son las más registradas).
- Varias especies "fantasma" lo son por **cambios de nombre científico** (p. ej. *Nasua nasua*
  frente a *Nasua narica*), no por desaparición. Se comunica como "sin registro", nunca como
  "extinta".
- Los registros marinos sin estado no se pueden explorar geográficamente.
- No se validó con usuarios reales del público objetivo (sería el siguiente paso).

## 4.6 Qué haría distinto / trabajo futuro

1. Prueba con 5 personas del público objetivo midiendo los 4 objetivos específicos.
2. Una vista de **sinonimia taxonómica** para separar los fantasmas "reales" de los cambios de nombre.
3. Agregar una vista de **tipo de vegetación** (`usvserieVII`) y de **áreas naturales
   protegidas** (`anp`): "¿están protegidos los lugares donde viven?".
4. Sustituir la consolidación por moda por la tabla oficial de la NOM-059 vigente.
5. Precalcular agregados por combinación de filtros si el volumen creciera a millones de filas.
6. URL con el estado de filtros para compartir una exploración en redes sociales.
