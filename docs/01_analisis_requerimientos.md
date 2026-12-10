# 1. Análisis de requerimientos

## 1.1 Contexto de la entrega

Examen extemporáneo UA2: un panel dinámico en **Dash** que permita explorar a fondo el
conjunto de ejemplares de mamíferos del SNIB (CONABIO), corte `20260301`, y que despierte
interés en el tema en un público definido.

## 1.2 Requerimientos funcionales

| ID | Requerimiento (enunciado del examen) | Cómo se atiende en el proyecto |
|----|--------------------------------------|--------------------------------|
| RF-1 | Panel dinámico en Dash | Aplicación `app.py` con Dash 4.5 y Plotly 7.2 |
| RF-2 | Explorar a fondo el dataset del SNIB | 6 capítulos que recorren taxonomía, espacio, estatus de conservación, vigencia del conocimiento (último registro), tiempo y tipo de registro, y bajan hasta la especie individual (carta coleccionable) |
| RF-3 | Estructura narrativa con buenas prácticas de *storytelling* | Arco con misterio: gancho (linterna + juego) → la pandilla → el territorio → la cuenta regresiva → aparición de los fantasmas → quién los busca → SE BUSCA (llamado a la acción). Ver `02_objetivos_y_publico.md` |
| RF-4 | Gráficos, paleta y tipografías coherentes con público y objetivo | Tema "nocturno" en `src/theme.py`; justificación en `04_memoria_proyecto.md` |
| RF-5 | Interactividad **a nivel datos** (seleccionar un segmento y profundizar en otras dimensiones) | Filtrado cruzado con 7 dimensiones (grupo, estado, categoría de riesgo, caja en el cielo de especies, periodo, tipo de registro, especie). Cada clic, arrastre o menú actualiza un estado global que recalcula **todas** las vistas, cifras, textos y carteles. *Drill-down* hasta la carta de cada especie |
| RF-6 | Mínimo 4 elementos visuales | 8 visualizaciones: mosaicos de grupos con barras, mapa hexagonal (cartograma), *waffle* de especies por riesgo, cielo de especies (constelación), barras temporales apiladas, carteles SE BUSCA, y en la carta: barras por estado y serie anual. Más 4 indicadores dinámicos |
| RF-7 | No "un mapa con puntitos" | El único mapa es un **cartograma hexagonal**: cada estado es un hexágono del mismo tamaño coloreado por la métrica elegida. No hay puntos de ejemplares |
| RF-8 | Acceso en línea, no local | Despliegue en Render (`render.yaml`) o Hugging Face Spaces (`Dockerfile`). Ver `README.md` |
| RF-9 | Entregar el código | Repositorio con ETL, app, assets y documentación |

## 1.3 Requerimientos no funcionales

| ID | Requerimiento | Decisión |
|----|---------------|----------|
| RNF-1 | Tiempo de respuesta por interacción < 1 s | Se precalcula un parquet compacto con tipos `category`; la app solo hace filtros y `groupby` en memoria |
| RNF-2 | Funcionar en un plan gratuito (≈512 MB RAM) | Solo 9 columnas; el parquet pesa unos pocos MB; un solo *worker* de gunicorn con hilos |
| RNF-3 | Sin dependencias de servicios externos de mapas | El cartograma hexagonal se dibuja con geometría propia (sin teselas, sin CDN, sin *token*) |
| RNF-4 | Legible para no especialistas | Lenguaje llano, nombres de ejes en español, textos "dato clave" que traducen cada gráfico en una frase |
| RNF-5 | Accesible | Paleta categórica validada para daltonismo (ΔE ≥ 8 entre pares adyacentes) y contraste ≥ 3:1; identidad nunca solo por color (etiquetas, ★, patrón rayado) |
| RNF-6 | Mantenible / modificable en vivo | Separación por capas (`data` → `figures` → `layout` / `callbacks`); todos los colores y fuentes en un solo archivo (`theme.py`) |
| RNF-7 | Responsivo | CSS con *grid* y *breakpoint* a 820 px |

## 1.4 Restricciones y supuestos

- El dataset mide **esfuerzo de registro**, no abundancia real.
  Además, el archivo mezcla ejemplares de museo con observaciones directas (incluida Naturalista) y fototrampeo, por lo que se agregó la dimensión "tipo de registro". Se aclara en el pie de página y en el capítulo 3.
- La categoría NOM-059 y el endemismo son atributos de la **especie**; se consolidan por especie
  en el ETL para que una especie no aparezca en dos categorías.
- Solo se usan registros identificados a nivel especie y con país = México; los descartes se
  cuantifican en `data/processed/perfil_calidad.json`.

## 1.5 Criterios de aceptación

1. La URL pública carga el panel sin instalar nada.
2. Al tocar un estado (o elegirlo en «¿De dónde eres?»), los grupos, el waffle, el cielo, la línea
   del tiempo, los carteles, los KPI y los textos cambian para reflejar solo ese estado.
3. Se pueden combinar filtros (p. ej. *Chiroptera* + *Oaxaca* + 1950–1980) y quitarlos uno a uno.
4. Al tocar una especie (cuadro, estrella o cartel) se abre su carta con datos propios.
5. Ningún gráfico queda vacío sin explicar por qué (mensaje "Sin registros…").
