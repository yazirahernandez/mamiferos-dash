"""
Estructura narrativa del panel "SE BUSCA · Los mamíferos que no ves".

  Gancho      → linterna + juego "¿cuántas especies crees?" + "¿de dónde eres?"
  01          → La pandilla invisible   (mosaicos por grupo, clicables)
  02          → Tu territorio           (mapa hexagonal, NO de puntos)
  03          → La cuenta regresiva     (waffle: 1 cuadro = 1 especie, NOM-059)
  04          → El cielo de las especies (constelación; aparece la zona fantasma)
  05          → ¿Quién los está buscando? (línea del tiempo por tipo de registro)
  06          → SE BUSCA                (carteles de fantasmas → llamado a la acción)
  Carta       → carta coleccionable de la especie (panel lateral)
"""
from dash import dcc, html

from . import data, figures, theme

G = theme.GRAPH_CONFIG


def _kpi(id_, etiqueta, extra=""):
    return html.Div(className=f"kpi {extra}", children=[
        html.Div(id=id_, className="kpi-valor"),
        html.Div(etiqueta, className="kpi-etiqueta"),
    ])


def _capitulo(num, titulo, entrada, cuerpo, pista, id_dato, clase=""):
    return html.Section(className=f"capitulo {clase}", children=[
        html.Div(className="cap-encabezado", children=[
            html.Span(f"{num:02d}", className="cap-num"),
            html.Div([html.H2(titulo, className="cap-titulo"),
                      html.P(entrada, className="cap-entrada")]),
        ]),
        html.Div(id=id_dato, className="dato-clave"),
        html.Div(cuerpo, className="tarjeta"),
        html.P(["☞ ", pista], className="pista"),
    ])


def _siluetas():
    """Mosaico de siluetas que solo se ve con la 'linterna' (cursor)."""
    emojis = "🦇🐭🦔🐆🐇🦌🐀🦥🐒🦇🐭🐋🦇🐭🐿️🦨🦡🦇"
    return html.Div(className="oculto", children=[
        html.Span(emojis[(i * 7) % len(emojis)], className="silueta",
                  style={"left": f"{(i * 37) % 100}%", "top": f"{(i * 53) % 100}%",
                         "fontSize": f"{22 + (i * 11) % 30}px",
                         "transform": f"rotate({(i * 29) % 40 - 20}deg)"})
        for i in range(60)
    ])


def construir() -> html.Div:
    a0, a1 = data.rango_anios()
    return html.Div(className="pagina", children=[
        dcc.Store(id="filtros", data=dict(data.FILTROS_VACIOS)),

        # ============================================================ GANCHO
        html.Header(id="hero", className="hero", children=[
            _siluetas(),
            html.Div(className="hero-contenido", children=[
                html.P("SNIB · CONABIO · 587 mil registros · 1800–2025", className="kicker"),
                html.H1(["Los mamíferos ", html.Span("que no ves", className="acento")]),
                html.P(["Mueve tu linterna 🔦 por esta pantalla. Ahí afuera, en la oscuridad, hay "
                        "cientos de especies que casi nadie ha visto. Algunas llevan ",
                        html.Strong("más de 35 años"), " sin que nadie las registre."],
                       className="hero-texto"),

                html.Div(className="juego", children=[
                    html.P("Antes de empezar: ¿cuántas especies de mamíferos crees que se han "
                           "registrado en México?", className="juego-pregunta"),
                    html.Div(className="juego-fila", children=[
                        html.Div(dcc.Slider(id="adivina", min=50, max=1000, step=10, value=200,
                                            marks={50: "50", 250: "250", 500: "500",
                                                   750: "750", 1000: "1000"},
                                            tooltip={"placement": "top", "always_visible": True},
                                            allow_direct_input=False),
                                 className="juego-slider"),
                        html.Button("Revelar", id="btn-revelar", className="btn-primario", n_clicks=0),
                    ]),
                    html.Div(id="revelacion", className="revelacion"),
                ]),

                html.Div(className="origen", children=[
                    html.Span("¿De dónde eres? ", className="origen-etq"),
                    dcc.Dropdown(id="mi-estado", options=data.estados(), placeholder="Elige tu estado…",
                                 className="dropdown", clearable=True),
                    html.Span("y el panel te contará la historia de tu territorio.",
                              className="origen-etq"),
                ]),
            ]),
        ]),

        html.Div(className="kpis", children=[
            _kpi("kpi-especies", "especies registradas"),
            _kpi("kpi-endemicas", "solo existen en México"),
            _kpi("kpi-riesgo", "en la lista de riesgo"),
            _kpi("kpi-fantasmas", "fantasmas (sin verse desde 1990)", "kpi-fantasma"),
        ]),

        # ------------------------------------------- barra de exploración
        html.Div(className="barra-filtros", children=[
            html.Span("Tu expedición:", className="barra-titulo"),
            html.Button("↺ Reiniciar", id="btn-reset", className="btn-reset", n_clicks=0),
            html.Div(id="chips", className="chips"),
            html.Span(id="kpi-registros", className="barra-registros"),
        ]),

        # ============================================================ 01
        _capitulo(
            1, "La pandilla invisible",
            "Cuando piensas en mamíferos piensas en jaguares. Pero la mayoría de los "
            "mamíferos de México caben en tu mano y salen de noche.",
            [html.Div(id="grupos", className="grupos")],
            "Toca un grupo para seguirle la pista en todo el panel. Toca otra vez para soltarlo.",
            "dato-1",
        ),

        # ============================================================ 02
        _capitulo(
            2, "Tu territorio",
            "Cada hexágono es un estado, todos del mismo tamaño: así Tlaxcala pesa lo mismo "
            "que Chihuahua y lo que importa es el color, no la extensión.",
            [
                html.Div(className="control-fila", children=[
                    html.Span("Pintar por:", className="control-etiqueta"),
                    dcc.RadioItems(id="metrica-mapa", value="especies", inline=True,
                                   className="pildoras",
                                   options=[{"label": v, "value": k}
                                            for k, v in figures.METRICAS_MAPA.items()]),
                ]),
                dcc.Graph(id="g-mapa", config={**G, "responsive": True}, className="g-hex"),
            ],
            "Toca un estado para explorarlo (o elígelo arriba en «¿De dónde eres?»).",
            "dato-2",
        ),

        # ============================================================ 03
        _capitulo(
            3, "La cuenta regresiva",
            "Cada cuadrito es una especie. Los rellenos son endémicos: solo existen aquí, "
            "y si desaparecen de México, desaparecen del planeta.",
            [
                html.Div(id="botones-riesgo", className="botones-riesgo"),
                dcc.Graph(id="g-waffle", config=G),
                html.Div(className="leyenda-waffle", children=[
                    html.Span("■ endémica de México"), html.Span("□ también vive fuera"),
                ]),
            ],
            "Toca una categoría para filtrar todo el panel, o un cuadrito para abrir la carta "
            "de esa especie.",
            "dato-3",
        ),

        # ============================================================ 04
        _capitulo(
            4, "El cielo de las especies",
            "Cada estrella es una especie. Cuanto más a la derecha, más reciente es su último "
            "registro; cuanto más alta, más veces se ha registrado. Las de la izquierda llevan "
            "décadas sin aparecer: son los fantasmas.",
            [dcc.Graph(id="g-cielo", config=G)],
            "Arrastra para encerrar un grupo de estrellas y todo el panel se enfocará en ellas. "
            "Toca una estrella para ver su carta. Doble clic para soltar.",
            "dato-4", clase="cap-cielo",
        ),

        # ============================================================ 05
        _capitulo(
            5, "¿Quién los está buscando?",
            "Durante un siglo, conocer a un mamífero significaba atraparlo y guardarlo en un "
            "museo. Hoy, cada vez más, significa una foto tomada por alguien con un teléfono.",
            [
                html.Div(className="control-fila", children=[
                    html.Span("Tipo de registro:", className="control-etiqueta"),
                    dcc.RadioItems(id="tipo-registro", value="todos", inline=True,
                                   className="pildoras",
                                   options=[{"label": "Todos", "value": "todos"}] + [
                                       {"label": t, "value": t} for t in theme.TIPO_ORDER[:4]]),
                ]),
                html.Div(className="control-fila", children=[
                    html.Span("Colorear por:", className="control-etiqueta"),
                    dcc.RadioItems(id="color-tiempo", value="tipo", inline=True, className="pildoras",
                                   options=[{"label": "Tipo de registro", "value": "tipo"},
                                            {"label": "Grupo", "value": "orden"}]),
                ]),
                dcc.Graph(id="g-tiempo", config=G),
            ],
            f"Arrastra sobre las barras para elegir un periodo ({a0}–{a1}). Doble clic para soltar.",
            "dato-5",
        ),

        # ============================================================ 06
        html.Section(className="capitulo se-busca", children=[
            html.Div(className="cap-encabezado", children=[
                html.Span("06", className="cap-num"),
                html.Div([html.H2("SE BUSCA", className="cap-titulo titulo-poster"),
                          html.P("Estas especies de tu selección no se han registrado desde antes "
                                 f"de {data.UMBRAL_FANTASMA}. Pueden ser raras, estar extintas, haber "
                                 "cambiado de nombre científico… o simplemente nadie ha ido a buscarlas.",
                                 className="cap-entrada")]),
            ]),
            html.Div(id="carteles", className="carteles"),
            html.Div(className="cierre", children=[
                html.H2("Lo que no se registra, no se puede proteger"),
                html.P("Hoy la mayoría de los registros nuevos vienen de personas que observan y "
                       "comparten una foto con fecha y lugar. Si algún día ves a uno de estos "
                       "fantasmas, tu foto puede ser la primera en décadas."),
                html.Div(className="enlaces", children=[
                    html.A("📸 Registra lo que ves en Naturalista", className="btn-primario",
                           href="https://www.naturalista.mx/", target="_blank"),
                    html.A("Busca fichas en EncicloVida →", href="https://enciclovida.mx/",
                           target="_blank"),
                    html.A("Conoce el SNIB →", href="http://www.snib.mx/", target="_blank"),
                ]),
            ]),
        ]),

        html.Footer(className="pie", children=[html.P(
            "Datos: CONABIO, Sistema Nacional de Información sobre Biodiversidad (SNIB), "
            "ejemplares de mamíferos, corte 2026-03-01. Solo registros en México identificados a "
            "especie, sin fósiles. Las cifras miden cuánto se ha registrado, no cuántos animales "
            "hay. «Fantasma» = sin registro desde antes de 1990 en el SNIB, no necesariamente extinta.")]),

        # ============================================= carta coleccionable (lateral)
        html.Aside(id="carta", className="carta-panel"),
    ])
