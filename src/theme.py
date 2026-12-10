"""
Identidad visual del panel "Los mamíferos que no ves".

Concepto: la mayoría de los mamíferos de México son pequeños y nocturnos
(roedores y murciélagos). El panel usa una paleta "nocturna": fondo azul
noche profundo y acentos ámbar (el brillo de los ojos en la oscuridad).

Todas las constantes de diseño viven aquí: si en la presentación piden
"cambia el color de X", este es el único archivo que hay que tocar.
"""
import plotly.graph_objects as go
import plotly.io as pio

# ---------------------------------------------------------------- superficies
BG = "#0B151B"          # fondo de página
SURFACE = "#0F1B22"     # tarjetas / superficie de gráficos
SURFACE_2 = "#16252E"   # tarjetas elevadas
GRID = "#22343E"        # rejilla recesiva
TEXT = "#ECE6D9"        # texto principal (marfil cálido)
TEXT_2 = "#9DAAB0"      # texto secundario
ACCENT = "#E3A33B"      # ámbar: "ojos en la oscuridad" (énfasis, selección)

# ------------------------------------------------------ paleta categórica
# Validada (modo oscuro, superficie #0F1B22): banda de luminosidad, croma,
# separación para daltonismo (ΔE ≥ 8) y contraste ≥ 3:1. Orden fijo.
CATEGORICAL = ["#CC8722", "#3FA8C9", "#E0607E", "#A08BE0", "#5FA83E"]
OTHER = "#5E6E76"       # "Otros órdenes"

# Los órdenes reciben color por identidad (no por rango) — se fija una sola
# vez en data.py a partir de los 5 órdenes con más especies del dataset.

# --------------------------------------------- tipo de registro (orden fijo)
# Orden de apilado validado (pares adyacentes ΔE CVD ≥ 11). El ámbar se
# reserva a "Observación directa": la ciencia ciudadana es la protagonista
# del llamado a la acción.
TIPO_ORDER = ["Colección científica", "Cita en literatura",
              "Fototrampeo y sensores", "Observación directa", "Sin dato"]
TIPO_COLORS = {
    "Colección científica": "#3FA8C9",
    "Cita en literatura": "#E0607E",
    "Fototrampeo y sensores": "#A08BE0",
    "Observación directa": "#CC8722",
    "Sin dato": OTHER,
}

IUCN_NOMBRES = {
    "LC": "Preocupación menor", "NT": "Casi amenazada", "VU": "Vulnerable",
    "EN": "En peligro", "CR": "En peligro crítico", "EW": "Extinta en vida silvestre",
    "EX": "Extinta", "DD": "Datos insuficientes", "NE": "No evaluada",
}

# ------------------------------------------------------ escala secuencial
# Una sola familia de tono: de la noche (poco) al ámbar brillante (mucho).
SEQUENTIAL = [
    [0.00, "#1A2A33"],
    [0.25, "#3D3A2C"],
    [0.50, "#7A5A24"],
    [0.75, "#C1862A"],
    [1.00, "#F6CF7C"],
]

# ------------------------------------------- categorías de riesgo NOM-059
# Escala ordinal de gravedad (gris → amarillo → naranja → rojo).
RISK_ORDER = [
    "Sin categoría",
    "Sujeta a protección especial",
    "Amenazada",
    "En peligro de extinción",
    "Probablemente extinta",
]
RISK_SHORT = {
    "Sin categoría": "Sin categoría",
    "Sujeta a protección especial": "Protección especial (Pr)",
    "Amenazada": "Amenazada (A)",
    "En peligro de extinción": "En peligro (P)",
    "Probablemente extinta": "Prob. extinta (E)",
}
RISK_COLORS = {
    "Sin categoría": "#4A5A62",
    "Sujeta a protección especial": "#D8B74A",
    "Amenazada": "#E08A3C",
    "En peligro de extinción": "#E0524E",
    "Probablemente extinta": "#B9B2A6",
}

# ------------------------------------------------- órdenes en lenguaje llano
ORDEN_ES = {
    "Rodentia": "Roedores", "Chiroptera": "Murciélagos", "Carnivora": "Carnívoros",
    "Soricomorpha": "Musarañas y topos", "Cetacea": "Ballenas y delfines",
    "Artiodactyla": "Venados y pecaríes", "Lagomorpha": "Conejos y liebres",
    "Didelphimorphia": "Tlacuaches", "Primates": "Monos", "Pilosa": "Osos hormigueros",
    "Perissodactyla": "Tapires", "Cingulata": "Armadillos", "Sirenia": "Manatíes",
}
ORDEN_EMOJI = {
    "Rodentia": "🐭", "Chiroptera": "🦇", "Carnivora": "🐆", "Soricomorpha": "🦔",
    "Cetacea": "🐋", "Artiodactyla": "🦌", "Lagomorpha": "🐇", "Didelphimorphia": "🐀",
    "Primates": "🐒", "Pilosa": "🦥", "Perissodactyla": "🐗", "Cingulata": "🛡️",
    "Sirenia": "🌊",
}

# ------------------------------------------- rareza de la carta coleccionable
# Por número de registros de la especie en México (tope inclusivo).
RAREZA = [("Legendaria", 10), ("Épica", 50), ("Rara", 300), ("Común", 10**9)]
RAREZA_COLORS = {"Legendaria": "#E3A33B", "Épica": "#A08BE0",
                 "Rara": "#3FA8C9", "Común": "#7C8A90"}

# ------------------------------------------------------------- tipografía
FONT_DISPLAY = "Fraunces, Georgia, serif"          # titulares editoriales
FONT_BODY = "'Inter', 'Segoe UI', system-ui, sans-serif"   # lectura y datos
FONT_POSTER = "'Special Elite', 'Courier New', monospace"  # carteles SE BUSCA
GOOGLE_FONTS = (
    "https://fonts.googleapis.com/css2?"
    "family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700"
    "&family=Inter:wght@400;500;600&family=Special+Elite&display=swap"
)

# ------------------------------------------------------ plantilla Plotly
pio.templates["nocturno"] = go.layout.Template(
    layout=dict(
        font=dict(family=FONT_BODY, color=TEXT, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=CATEGORICAL + [OTHER],
        margin=dict(l=10, r=10, t=10, b=10),
        hoverlabel=dict(
            bgcolor=SURFACE_2, bordercolor=ACCENT,
            font=dict(family=FONT_BODY, color=TEXT, size=13),
        ),
        xaxis=dict(gridcolor=GRID, zeroline=False, linecolor=GRID,
                   tickfont=dict(color=TEXT_2), title_font=dict(color=TEXT_2)),
        yaxis=dict(gridcolor=GRID, zeroline=False, linecolor=GRID,
                   tickfont=dict(color=TEXT_2), title_font=dict(color=TEXT_2)),
        legend=dict(font=dict(color=TEXT_2), bgcolor="rgba(0,0,0,0)"),
        dragmode=False,
    )
)
pio.templates.default = "nocturno"

GRAPH_CONFIG = {"displayModeBar": False, "locale": "es"}
