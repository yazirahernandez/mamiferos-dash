"""
Punto de entrada.

Local:      python app.py            → http://127.0.0.1:8050
Producción: gunicorn app:server      (lo usa Render / Docker)
"""
import os

from dash import Dash

from src import callbacks, layout, theme

app = Dash(
    __name__,
    title="Los mamíferos que no ves · SNIB",
    external_stylesheets=[theme.GOOGLE_FONTS],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"},
               {"name": "description",
                "content": "Panel interactivo sobre los mamíferos de México (datos SNIB-CONABIO)."}],
)
server = app.server          # objeto WSGI para gunicorn

app.layout = layout.construir
callbacks.registrar(app)

if __name__ == "__main__":
    app.run(debug=os.environ.get("DASH_DEBUG", "0") == "1",
            host="0.0.0.0", port=int(os.environ.get("PORT", 8050)))
