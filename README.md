# SE BUSCA · Los mamíferos que no ves 🦇🔦

Panel interactivo en **Dash** para explorar los registros de mamíferos de México del
**SNIB · CONABIO** (corte 2026-03-01). Examen extemporáneo UA2.

- **Público:** jóvenes universitarios no especialistas (campaña hipotética CONABIO + museo).
- **El misterio:** de 684 especies registradas en México, **75 no se han vuelto a registrar desde
  antes de 1990**. El panel lleva a descubrirlas y termina invitando a salir a buscarlas.
- **Historia en 6 capítulos:** La pandilla invisible · Tu territorio · La cuenta regresiva ·
  El cielo de las especies · ¿Quién los está buscando? · SE BUSCA.
- **Mecánicas:** linterna que revela siluetas, juego de adivinar, «¿De dónde eres?» (personaliza
  todo), cartograma hexagonal, *waffle* de 1 cuadro = 1 especie, constelación de especies con
  selección por caja, carteles SE BUSCA y **carta coleccionable** con rareza por especie.
- **Interactividad a nivel datos:** 7 dimensiones de filtro combinables (grupo, estado, riesgo,
  zona del cielo, periodo, tipo de registro, especie); cada gesto recalcula todo el panel.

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
