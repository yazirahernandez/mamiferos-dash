# 5. Guion de presentación (5 min) y preparación para la modificación en vivo

## 5.1 Guion (≈ 5 minutos)

**0:00–0:40 · Escenario y público**
"Imaginen una campaña de CONABIO con un museo universitario: *SE BUSCA, los mamíferos que no ves*.
El público son jóvenes universitarios que no estudian biología. Conocen al jaguar, pero no saben
que casi todos los mamíferos de México son roedores y murciélagos, ni que hay especies que nadie
ha registrado en décadas. Objetivo: que se queden con eso y con una acción: salir a buscarlas."

**0:40–1:10 · Gancho**
Mover el cursor: la linterna revela siluetas. Pedir al público que adivine cuántas especies hay;
mover el deslizador, **Revelar** → 684. Elegir un estado en «¿De dónde eres?».

**1:10–1:40 · 01 La pandilla invisible**
"Roedores y murciélagos son el 68 %." Tocar **🦇 Murciélagos**: cifras, mapa, waffle, cielo y
carteles cambian. *Esto es interactividad a nivel datos.*

**1:40–2:10 · 02 Tu territorio**
"Es un cartograma: cada estado es un hexágono igual, no un mapa de puntos." Cambiar a
**Fantasmas**. Tocar un estado; mostrar el texto "fantasmas locales" y los chips combinados.

**2:10–2:40 · 03 La cuenta regresiva**
"Cada cuadro es una especie." Tocar **En peligro (P)**; tocar un cuadro → se abre la carta
coleccionable (rareza, atributos, dónde y cuándo se registró). Cerrar.

**2:40–3:20 · 04 El cielo de las especies**
Reiniciar. "Cada estrella es una especie; a la izquierda, la zona fantasma: 75 especies sin
registro desde antes de 1990." Arrastrar una caja sobre la zona → todo el panel habla solo de ellas.

**3:20–3:40 · 05 ¿Quién los está buscando?**
"Los museos colectaron sobre todo en los 60s; desde 2010 el 91 % de los registros son fotos de
personas y cámaras trampa."

**3:40–4:00 · 06 SE BUSCA**
Carteles de los fantasmas de la selección y el botón a Naturalista: "tu foto puede ser la
primera en décadas".

**4:00–5:00 · Arquitectura**
Diagrama de `docs/03_arquitectura_datos.md`: SQLite de 2 GB → ETL → parquet de 3 MB →
`data.py` → `figures.py` → `layout` / `callbacks`. Explicar el **estado único de filtros**, el
patrón `excluir=` y que las estadísticas por especie se calculan sobre la selección.

## 5.2 Modificaciones probables en vivo, dónde se hacen

| Si piden… | Archivo | Qué cambiar |
|-----------|---------|-------------|
| Cambiar el umbral de "fantasma" (p. ej. 2000) | `src/data.py` → `UMBRAL_FANTASMA` | Un número; el texto del KPI está en `src/layout.py` |
| Cambiar el color de acento | `src/theme.py` → `ACCENT` **y** `assets/style.css` → `--accent` (y `--Dash-Fill-Interactive-Strong`) | Hex |
| Cambiar colores de grupos / tipos / riesgo | `src/theme.py` → `CATEGORICAL`, `TIPO_COLORS`, `RISK_COLORS` | Hex |
| Cambiar la escala de color del mapa | `src/theme.py` → `SEQUENTIAL` | Lista de colores |
| Cambiar un emoji o nombre de grupo | `src/theme.py` → `ORDEN_EMOJI`, `ORDEN_ES` | Texto |
| Cambiar los cortes de rareza | `src/theme.py` → `RAREZA` | Topes |
| Mostrar más carteles | `src/callbacks.py` → `_carteles`: `.head(8)` | `.head(12)` |
| Cambiar columnas del waffle | `src/figures.py` → `waffle_riesgo(columnas=36)` | Número |
| Agregar una métrica al mapa | `src/data.py` → `por_estado()` (nueva rama) y `src/figures.py` → `METRICAS_MAPA` | Un `elif` + una entrada |
| Cambiar ejes del cielo (p. ej. primer registro en x) | `src/figures.py` → `cielo()`: `x=s["primero"]`; en `data.especies_en_cielo` usar `"primero"` | 2 líneas |
| Mover un estado en el mapa hexagonal | `src/figures.py` → diccionario `HEX` (columna, fila) | Coordenadas |
| Cambiar la tipografía | `src/theme.py` → `FONT_*`, `GOOGLE_FONTS` y `assets/style.css` → `--display`, `--body`, `--poster` | Nombre de la fuente |
| Cambiar un texto de la historia | `src/layout.py` (fijos) o `src/callbacks.py` → `_dato_*` (dinámicos) | Texto |
| Agregar un filtro nuevo (p. ej. UICN) | `data.FILTROS_VACIOS`, `aplicar_filtros`, `describir_filtros` + control en `layout` + `Input` en `actualizar_filtros` | Seguir el patrón de `tipo` |

Flujo: editar → `python app.py` para verificar en local → `git commit` y `git push` → Render
vuelve a desplegar solo (1–3 min).

## 5.3 Preguntas probables

- **¿Por qué no un mapa normal?** El enunciado excluye el mapa de puntos. Un coroplético hace
  que los estados grandes dominen; el cartograma hexagonal da a todos el mismo peso visual.
- **¿"Fantasma" quiere decir extinta?** No: sin registro en el SNIB desde antes de 1990. Puede
  ser rareza, extinción, falta de búsqueda o cambio de nombre científico.
- **¿Por qué 684 especies si México tiene unas 564?** Son especies *con registros*; ver limitaciones.
- **¿Qué es interactivo a nivel datos?** Siete dimensiones de filtro combinables; cada gesto
  cambia el subconjunto de datos y recalcula todas las vistas, cifras, textos y carteles.
- **¿Por qué parquet?** Columnar, comprimido, conserva tipos; 2 GB → 3 MB.
- **¿Cómo escalaría?** Precalcular agregados o usar DuckDB sobre el parquet.
