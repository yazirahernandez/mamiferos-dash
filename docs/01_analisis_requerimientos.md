# 1. Análisis de requerimientos

## 1.1 Contexto de la entrega

Este documento resume lo que pedía el **examen extemporáneo de la UA2** y cómo lo fui aterrizando para armar el dashboard en **Dash** con los datos de mamíferos de México del **SNIB (CONABIO)**, corte `20260301`. La meta no era solo mostrar números, sino hacer algo que cualquier compañero o visitante pudiera explorar sin aburrirse y que realmente despertara curiosidad por el tema.

## 1.2 Requerimientos funcionales

| ID | Qué pedía el examen | Cómo lo resolví en el repo |
|----|----------------------|----------------------------|
| RF-1 | Panel dinámico en Dash | App en `app.py` con Dash 4.5 y Plotly 7.2 |
| RF-2 | Explorar bien el dataset del SNIB | 6 capítulos que van pasando por grupos, estados, riesgo, qué tan recientes son los registros, línea del tiempo y tipo de registro, hasta llegar a la carta de cada especie |
| RF-3 | Narrativa con *storytelling* | Arco con gancho: linterna + juego → la pandilla → el territorio → la cuenta regresiva → especies "fantasma" (sin registros recientes) → quién los busca → SE BUSCA para salir a buscarlos (más detalle en `02_objetivos_y_publico.md`) |
| RF-4 | Gráficos, paleta y fuentes acordes al público | Tema oscuro en `src/theme.py` pensado para la vibra nocturna/museo; detalles en `04_memoria_proyecto.md` |
| RF-5 | Interactividad **a nivel datos** (cruzar dimensiones y profundizar) | 7 filtros combinables (grupo, estado, categoría de riesgo, caja en el cielo de especies, periodo, tipo de registro y especie). Cualquier clic, selección o menú actualiza un estado compartido y recalcula todo el panel, incluyendo bajar hasta la carta individual de cada especie |
| RF-6 | Al menos 4 visualizaciones | 8 gráficas principales (mosaicos de grupos con barras, cartograma hexagonal, *waffle* por riesgo, constelación/cielo de especies, barras temporales apiladas, carteles SE BUSCA y, dentro de la carta, barras por estado y serie anual), además de 4 KPI dinámicos |
| RF-7 | Nada de "un mapa con puntitos" | En vez de puntos sueltos, usé un **cartograma hexagonal**: cada estado es un hexágono del mismo tamaño pintado según la métrica activa |
| RF-8 | Que se pueda ver en línea, no solo en mi compu | Configurado para desplegar en Render (`render.yaml`) o Hugging Face Spaces (`Dockerfile`). Pasos en `README.md` |
| RF-9 | Entregar el código | Repositorio ordenado con el ETL, la app, los *assets* y la documentación |

## 1.3 Requerimientos no funcionales

| ID | Requerimiento no funcional | Qué hice para cumplirlo |
|----|----------------------------|-------------------------|
| RNF-1 | Que responda rápido (< 1 s) al interactuar | Precalculé un archivo `parquet` ligero con columnas `category` para que la app solo filtre y haga `groupby` en memoria |
| RNF-2 | Que aguante en un plan gratis (~512 MB de RAM) | Dejé solo 9 columnas útiles en el parquet final, pesa pocos megas y corre con un solo *worker* de gunicorn con hilos |
| RNF-3 | Sin depender de servicios externos de mapas | Dibujé el cartograma hexagonal con geometría propia, sin teselas externas, CDNs ni *tokens* |
| RNF-4 | Fácil de entender para quien no es del área | Evité tecnicismos innecesarios, puse ejes en español y agregué notas de "dato clave" para resumir cada gráfica en una idea clara |
| RNF-5 | Accesible | Elegí una paleta categórica cuidando el contraste (ΔE ≥ 8 entre colores cercanos y contraste ≥ 3:1) y apoyando la información con etiquetas, ★ o rayados en vez de depender solo del color |
| RNF-6 | Fácil de editar o ajustar sin romper todo | Separé el código por capas (`data` → `figures` → `layout` / `callbacks`) y centralicé colores y fuentes en `theme.py` |
| RNF-7 | Que se vea bien en pantallas distintas | CSS con *grid* y un *breakpoint* en 820 px para que no se aplaste |

## 1.4 Cosas a tener en cuenta (restricciones y supuestos)

- **Esfuerzo de muestreo vs. abundancia:** que haya más registros en un lugar no significa que haya más animales ahí, sino que se ha registrado más. También se mezclan ejemplares de museo, observaciones directas (como Naturalista) y fototrampeo, por eso sumé el filtro de "tipo de registro" y lo aclaro al pie y en el capítulo 3.
- **Riesgo y endemismo por especie:** NOM-059 y endemismo se consolidan a nivel de especie durante el ETL para evitar que una misma especie salga duplicada en distintas categorías.
- **Limpieza de registros:** solo conservé registros identificados a nivel de especie y dentro de México; lo que se descartó queda registrado en `data/processed/perfil_calidad.json`.

## 1.5 Cómo saber que quedó bien (criterios de aceptación)

1. Abrir la URL pública y ver el panel funcionando sin tener que instalar nada.
2. Seleccionar un estado (en el mapa o en «¿De dónde eres?») y comprobar que los grupos, el *waffle*, el cielo, la línea del tiempo, los carteles, los KPI y los textos cambian solo a ese estado.
3. Combinar filtros (por ejemplo *Chiroptera* + *Oaxaca* + 1950–1980) y poder quitarlos uno por uno sin errores.
4. Hacer clic en una especie (en un cuadro, estrella o cartel) y ver su carta con su información específica.
5. Si un filtro deja algún gráfico sin datos, que muestre un mensaje claro ("Sin registros…") en vez de quedarse en blanco sin explicación.
