# SE BUSCA · Los mamíferos que no ves 

Dashboard interactivo hecho con **Dash** para explorar los registros de mamíferos en México usando los datos abiertos del **SNIB · CONABIO** (corte del 2026-03-01).

Este proyecto lo desarrollé para el **examen extemporáneo de la UA2**. La idea era plantear una campaña hipotética entre CONABIO y un museo digital dirigida a estudiantes universitarios que no son biólogos ni especialistas ni nada relacionado , usando datos reales para contar una historia sencilla y fácil de explorar para el lector.

## De qué trata

En México hay **684 especies** de mamíferos registradas en la base, pero **75 de ellas no tienen ningún registro nuevo desde antes de 1990**. El dashboard está armado para ir descubriendo qué pasó con esas especies poco a poco y cerrar invitando a salir a buscarlas para que tambien exista aprticipacion ciudadana.

El recorrido está dividido en 6 secciones:
1. **La pandilla invisible**
2. **Tu territorio**
3. **La cuenta regresiva**
4. **El cielo de las especies**
5. **¿Quién los está buscando?**
6. **SE BUSCA**

## Qué incluye el panel

- **Dinámicas visuales:** una linterna que va revelando siluetas, un minijuego para adivinar especies y un selector de *«¿De dónde eres?»* que adapta la vista según tu estado.
- **Gráficas:** un cartograma hexagonal, un gráfico *waffle* (donde 1 cuadro equivale a 1 especie), una vista tipo constelación con selección por caja, carteles de "SE BUSCA" y una carta coleccionable por especie según qué tan rara es.
- **Filtros:** tiene 7 filtros que se combinan entre sí (grupo, estado, categoría de riesgo, zona del cielo, periodo, tipo de registro y especie) y actualizan todo el tablero al momento.

![Vista del panel](docs/img/panel_completo.png)

**Panel en línea:** `https://<tu-servicio>.onrender.com` ← *poner aquí la URL tras desplegar*

## Estructura

```
├── app.py                    # entrada (gunicorn app:server)
├── src/
│   ├── theme.py              # paleta, tipografías, plantilla Plotly
│   ├── data.py               # carga, filtrado cruzado, agregaciones
│   ├── figures.py            # una función por gráfico
│   ├── layout.py             # estructura narrativa
│   └── callbacks.py          # estado de filtros + renderizado
├── assets/style.css · assets/linterna.js
├── data/
│   ├── processed/ejemplares.parquet      # 587,906 registros limpios (2.9 MB)
│   ├── processed/perfil_calidad.json     # resumen del ETL
│   └── geo/mexico_estados.geojson
├── etl/build_dataset.py      # SQLite del SNIB → parquet
├── docs/                     # documentación del proyecto
├── requirements.txt · render.yaml · Procfile · Dockerfile
```

## Documentación

1. [Análisis de requerimientos](docs/01_analisis_requerimientos.md)
2. [Escenario, público, objetivos y plan de desarrollo](docs/02_objetivos_y_publico.md)
3. [Manipulación y arquitectura de datos](docs/03_arquitectura_datos.md)
4. [Memoria del proyecto (retrospectiva)](docs/04_memoria_proyecto.md)
5. [Guion de presentación y cambios en vivo](docs/05_guion_presentacion.md)

## Ejecutar en local

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                                       # http://127.0.0.1:8050
```

Regenerar los datos (opcional; el parquet ya viene incluido):

```bash
python etl/build_dataset.py ruta/a/mamiferos.20260301.sqlite.zip
```

## Publicar en línea (Render, gratis)

1. Sube esta carpeta a un repositorio **público** de GitHub:
   ```bash
   git init && git add . && git commit -m "Panel mamíferos SNIB"
   git branch -M main
   git remote add origin https://github.com/<usuario>/mamiferos-dash.git
   git push -u origin main
   ```
2. En [render.com](https://render.com) → **New + → Blueprint** → elige el repositorio.
   Render lee `render.yaml` y despliega solo (≈ 3–5 min).
   *(Alternativa: New + → Web Service, Build `pip install -r requirements.txt`,
   Start `gunicorn app:server --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT`.)*
3. Copia la URL `https://….onrender.com` en este README.

> El plan gratuito de Render "duerme" el servicio tras 15 min sin visitas; la primera carga
> tarda ~30–50 s. **Abre la URL un par de minutos antes de presentar.**

**Alternativa: Hugging Face Spaces.** Crea un Space con SDK **Docker** y sube el repositorio;
el `Dockerfile` ya expone el puerto 7860.

## Datos y licencia

CONABIO. Sistema Nacional de Información sobre Biodiversidad (SNIB), ejemplares de mamíferos,
corte 2026-03-01. Las licencias por proyecto vienen en `mamiferoslicencia.csv` dentro del zip
original.
