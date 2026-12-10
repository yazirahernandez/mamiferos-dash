"""
Interactividad del panel.

Flujo (filtrado cruzado con estado único):

  clic / arrastre / botón / menú ──► actualizar_filtros() ──► dcc.Store "filtros"
                                                                   │
  mosaicos, mapa, waffle, cielo, tiempo, cifras, textos, carteles, carta
                                  ◄── renderizar() ◄───────────────┘

Cada vista se filtra por TODAS las dimensiones excepto la suya (contexto).
La especie seleccionada no filtra: abre su carta y se resalta en cada vista.
"""
from __future__ import annotations

import math

from dash import ALL, Input, Output, State, ctx, dcc, html, no_update

from . import data, figures, theme


def _cap(t: str) -> str:
    return t[:1].upper() + t[1:] if t else ""


def _toggle(f: dict, clave: str, valor):
    f[clave] = None if f.get(clave) == valor else valor


def _salida(f: dict):
    """Filtros + limpiar clickData (permite re-clic) + sincronizar controles."""
    return (f, None, None, None, f.get("tipo") or "todos", f.get("estado"))


def registrar(app):

    # ======================================================== 1. filtros
    @app.callback(
        Output("filtros", "data"),
        Output("g-mapa", "clickData"),
        Output("g-waffle", "clickData"),
        Output("g-cielo", "clickData"),
        Output("tipo-registro", "value"),
        Output("mi-estado", "value"),
        Input({"tipo": "grupo", "orden": ALL}, "n_clicks"),
        Input("g-mapa", "clickData"),
        Input({"tipo": "riesgo-btn", "cat": ALL}, "n_clicks"),
        Input("g-waffle", "clickData"),
        Input("g-cielo", "clickData"),
        Input("g-cielo", "selectedData"),
        Input("g-tiempo", "selectedData"),
        Input({"tipo": "cartel", "sp": ALL}, "n_clicks"),
        Input({"tipo": "chip", "clave": ALL}, "n_clicks"),
        Input({"tipo": "cerrar", "id": ALL}, "n_clicks"),
        Input("btn-reset", "n_clicks"),
        Input("tipo-registro", "value"),
        Input("mi-estado", "value"),
        State("filtros", "data"),
        prevent_initial_call=True,
    )
    def actualizar_filtros(_g, mapa, _r, waffle, cielo_click, cielo_sel, tiempo,
                           _c, _chips, _cerrar, _reset, tipo, mi_estado, f):
        f = dict(f or data.FILTROS_VACIOS)
        t = ctx.triggered_id
        valor = ctx.triggered[0]["value"] if ctx.triggered else None
        nada = (no_update,) * 6

        # Botones creados dinámicamente disparan con n_clicks 0/None al redibujarse.
        if isinstance(t, dict) and not valor:
            return nada

        if t == "btn-reset":
            return _salida(dict(data.FILTROS_VACIOS))

        if isinstance(t, dict):
            tipo_btn = t["tipo"]
            if tipo_btn == "grupo":
                _toggle(f, "orden", t["orden"])
            elif tipo_btn == "riesgo-btn":
                _toggle(f, "riesgo", t["cat"])
            elif tipo_btn == "cartel":
                f["especie"] = t["sp"]
            elif tipo_btn == "chip":
                f[t["clave"]] = None
            elif tipo_btn == "cerrar":
                f["especie"] = None
            return _salida(f)

        if t == "mi-estado":
            if mi_estado == f.get("estado"):
                return nada
            f["estado"] = mi_estado
            return _salida(f)

        if t == "tipo-registro":
            nuevo = None if tipo in (None, "todos") else tipo
            if nuevo == f.get("tipo"):
                return nada
            f["tipo"] = nuevo
            return _salida(f)

        if t == "g-mapa" and mapa:
            p = mapa["points"][0]
            if p.get("customdata"):
                _toggle(f, "estado", p["customdata"])
            return _salida(f)

        prop = ctx.triggered[0]["prop_id"] if ctx.triggered else ""

        if prop in ("g-waffle.clickData", "g-cielo.clickData"):
            ev = waffle if prop.startswith("g-waffle") else cielo_click
            if not ev:
                return nada
            cd = ev["points"][0].get("customdata")
            if cd:
                sp = cd[0]
                f["especie"] = None if f.get("especie") == sp else sp
            return _salida(f)

        if prop == "g-tiempo.selectedData":
            if tiempo and tiempo.get("range") and tiempo["range"].get("x"):
                x0, x1 = sorted(tiempo["range"]["x"])
                nuevo = [int(round(x0 + 0.5)), int(round(x1 - 0.5))]
            else:
                nuevo = None
            if nuevo == f.get("anio"):
                return nada
            f["anio"] = nuevo
            return _salida(f)

        if prop == "g-cielo.selectedData":
            if cielo_sel and cielo_sel.get("range"):
                x0, x1 = sorted(cielo_sel["range"]["x"])
                y0, y1 = sorted(cielo_sel["range"]["y"])
                nuevo = [round(x0, 1), round(x1, 1), round(y0, 3), round(y1, 3)]
            else:
                nuevo = None
            if nuevo == f.get("cielo"):
                return nada
            f["cielo"] = nuevo
            return _salida(f)

        return nada

    # ======================================================== 2. juego de adivinar
    @app.callback(
        Output("revelacion", "children"),
        Input("btn-revelar", "n_clicks"),
        State("adivina", "value"),
        prevent_initial_call=True,
    )
    def revelar(_n, apuesta):
        st = data.stats_especies(data.cargar())
        real = len(st)
        dif = apuesta - real
        if abs(dif) <= real * 0.1:
            veredicto = "🎯 ¡Casi exacto!"
        elif dif < 0:
            veredicto = f"Te quedaste corto por {-dif:,}."
        else:
            veredicto = f"Te pasaste por {dif:,}."
        g = data.grupos(data.cargar())
        top2 = g.head(2)
        pct = top2["especies"].sum() / g["especies"].sum()
        return [
            html.Span(veredicto, className="rev-veredicto"),
            html.Span([" Hay ", html.Strong(f"{real:,}"), " especies con registros en el SNIB. Y el ",
                       html.Strong(f"{pct:.0%}"), " son ",
                       " y ".join(theme.ORDEN_ES[o].lower() for o in top2["orden"]), ". ¿Sorprendido? "
                       "Baja y descubre al resto de la pandilla. ↓"]),
        ]

    # ======================================================== 3. render
    @app.callback(
        Output("grupos", "children"),
        Output("g-mapa", "figure"),
        Output("botones-riesgo", "children"),
        Output("g-waffle", "figure"),
        Output("g-cielo", "figure"),
        Output("g-tiempo", "figure"),
        Output("kpi-especies", "children"),
        Output("kpi-endemicas", "children"),
        Output("kpi-riesgo", "children"),
        Output("kpi-fantasmas", "children"),
        Output("kpi-registros", "children"),
        Output("chips", "children"),
        Output("dato-1", "children"),
        Output("dato-2", "children"),
        Output("dato-3", "children"),
        Output("dato-4", "children"),
        Output("dato-5", "children"),
        Output("carteles", "children"),
        Output("carta", "children"),
        Output("carta", "className"),
        Input("filtros", "data"),
        Input("metrica-mapa", "value"),
        Input("color-tiempo", "value"),
    )
    def renderizar(f, metrica, color_tiempo):
        f = f or dict(data.FILTROS_VACIOS)
        df = data.cargar()
        sp_cielo = data.especies_en_cielo(df, f)

        def filt(*excluir):
            return data.aplicar_filtros(df, f, excluir=("especie",) + excluir, sp_cielo=sp_cielo)

        base = filt()
        st_base = data.stats_especies(base)
        k = data.kpis(base, st_base)

        d_grp = filt("orden")
        d_map = filt("estado")
        st_waf = data.stats_especies(filt("riesgo"))
        st_cie = data.stats_especies(filt("cielo"))
        d_tie = filt("anio")

        g = data.grupos(d_grp)
        ag_mapa = data.por_estado(d_map, metrica)

        return (
            _mosaicos(g, f),
            figures.mapa_hex(ag_mapa, f, metrica),
            _botones_riesgo(st_waf, f),
            figures.waffle_riesgo(st_waf, f),
            figures.cielo(st_cie, f),
            figures.linea_tiempo(data.por_anio(d_tie, color_tiempo), f, color_tiempo),
            f"{k['especies']:,}", f"{k['endemicas']:,}", f"{k['en_riesgo']:,}",
            f"{k['fantasmas']:,}", f"{k['registros']:,} registros",
            _chips(f),
            _dato_grupos(g, f, st_base),
            _dato_mapa(ag_mapa, metrica, f, k),
            _dato_riesgo(k),
            _dato_cielo(st_base, f),
            _dato_tiempo(d_tie, f),
            _carteles(st_base),
            *_carta(df, f.get("especie")),
        )


# ================================================================ componentes
def _chips(f):
    chips = [html.Button([etq, html.Span(" ×", className="chip-x")],
                         id={"tipo": "chip", "clave": clave}, className="chip", n_clicks=0)
             for clave, etq in data.describir_filtros(f)]
    return chips or [html.Span("Todo México, todos los años. Toca cualquier gráfico para "
                               "empezar a rastrear.", className="chips-vacio")]


def _mosaicos(g, f):
    if g.empty:
        return html.P("Sin especies para esta selección.", className="vacio")
    vmax = g["especies"].max()
    total = g["especies"].sum()
    sel = f.get("orden")
    out = []
    for _, r in g.iterrows():
        o = r["orden"]
        color = data.color_de(o)
        clase = "grupo" + (" activo" if sel == o else "") + (" apagado" if sel and sel != o else "")
        out.append(html.Button(
            id={"tipo": "grupo", "orden": o}, n_clicks=0, className=clase,
            style={"--c": color},
            children=[
                html.Span(theme.ORDEN_EMOJI.get(o, "🐾"), className="grupo-emoji"),
                html.Span(theme.ORDEN_ES.get(o, o), className="grupo-nombre"),
                html.Span(o, className="grupo-latin"),
                html.Span([html.Strong(f"{r['especies']:,}"), " especies"], className="grupo-num"),
                html.Span(className="grupo-barra", children=html.Span(
                    style={"width": f"{r['especies'] / vmax * 100:.0f}%"})),
                html.Span(f"{r['especies'] / total:.0%} de la selección", className="grupo-pct"),
            ]))
    return out


def _botones_riesgo(st, f):
    if st.empty:
        return []
    cuenta = st["riesgo"].value_counts()
    sel = f.get("riesgo")
    out = []
    for cat in reversed(theme.RISK_ORDER):
        n = int(cuenta.get(cat, 0))
        if not n:
            continue
        end = int(st[(st["riesgo"] == cat) & st["endemica"]].shape[0])
        out.append(html.Button(
            id={"tipo": "riesgo-btn", "cat": cat}, n_clicks=0,
            className="riesgo-btn" + (" activo" if sel == cat else ""),
            style={"--c": theme.RISK_COLORS[cat]},
            children=[html.Span(className="punto"),
                      html.Span(theme.RISK_SHORT[cat], className="rb-nombre"),
                      html.Strong(f"{n}"),
                      html.Span(f"{end} endémicas", className="rb-sub")]))
    return out


def _carteles(st):
    gh = st[st["fantasma"]].sort_values("registros", ascending=False).head(8)
    if gh.empty:
        return [html.P("¡Buenas noticias! En tu selección no hay fantasmas: todas las especies "
                       "se han registrado desde 1990.", className="vacio")]
    out = []
    for _, r in gh.iterrows():
        nombre = _cap(r["nombre_comun"]) or r["especie"]
        out.append(html.Button(
            id={"tipo": "cartel", "sp": r["especie"]}, n_clicks=0, className="cartel",
            children=[
                html.Span("SE BUSCA", className="cartel-titulo"),
                html.Span(theme.ORDEN_EMOJI.get(r["orden"], "🐾"), className="cartel-emoji"),
                html.Span(nombre, className="cartel-nombre"),
                html.Span(r["especie"], className="cartel-latin"),
                html.Span(f"Visto por última vez: {int(r['ultimo'])}", className="cartel-dato"),
                html.Span(f"{int(r['registros'])} registros · {int(r['n_estados'])} estados",
                          className="cartel-dato2"),
                html.Span("RECOMPENSA: tu foto en Naturalista", className="cartel-recompensa"),
            ]))
    return out


def _carta(df, especie):
    if not especie:
        return [], "carta-panel"
    d = data.ficha_especie(df, especie)
    if d is None:
        return [], "carta-panel"
    color = data.color_de(d["orden"])
    rc = theme.RAREZA_COLORS[d["rareza"]]
    q = especie.replace(" ", "+")
    reciente = d["serie"][d["serie"].index >= 2010].sum() / max(1, d["serie"].sum())
    sin_verse = 2025 - d["anio_max"] if d["anio_max"] else None
    atributos = [
        ("Rastro", min(1, math.log10(d["registros"] + 1) / 4.3), f"{d['registros']:,} registros"),
        ("Territorio", d["n_estados"] / 32, f"{d['n_estados']} de 32 estados"),
        ("Visibilidad hoy", reciente, f"{reciente:.0%} desde 2010"),
        ("Misterio", min(1, (sin_verse or 0) / 60), f"{sin_verse} años sin registro" if sin_verse else "s/d"),
    ]
    fantasma = d["anio_max"] is not None and d["anio_max"] < data.UMBRAL_FANTASMA
    carta = html.Div(className="carta", style={"--rareza": rc, "--c": color}, children=[
        html.Button("×", id={"tipo": "cerrar", "id": "x"}, n_clicks=0, className="carta-cerrar"),
        html.Div(className="carta-cabeza", children=[
            html.Span(d["rareza"].upper(), className="carta-rareza"),
            html.Span("👻 FANTASMA" if fantasma else "", className="carta-fantasma"),
        ]),
        html.Div(theme.ORDEN_EMOJI.get(d["orden"], "🐾"), className="carta-emoji"),
        html.H3(_cap(d["nombre_comun"]) or html.I(especie), className="carta-nombre"),
        html.P(html.I(especie), className="carta-latin"),
        html.P(f"{theme.ORDEN_ES.get(d['orden'], d['orden'])} · {d['familia']}", className="carta-taxo"),
        html.Div(className="carta-badges", children=[
            html.Span(theme.RISK_SHORT.get(d["riesgo"], d["riesgo"]), className="badge",
                      style={"borderColor": theme.RISK_COLORS.get(d["riesgo"]),
                             "color": theme.RISK_COLORS.get(d["riesgo"])}),
            html.Span("★ Endémica" if d["endemica"] else "También vive fuera",
                      className="badge" + (" badge-acento" if d["endemica"] else "")),
            html.Span(f"UICN: {theme.IUCN_NOMBRES.get(d['iucn'], d['iucn'])}", className="badge"),
        ]),
        html.Div(className="atributos", children=[
            html.Div(className="atributo", children=[
                html.Span(n, className="at-nombre"),
                html.Span(className="at-barra", children=html.Span(style={"width": f"{v * 100:.0f}%"})),
                html.Span(txt, className="at-valor"),
            ]) for n, v, txt in atributos
        ]),
        html.P(f"Último registro: {d['anio_max']} en {d['donde_ultimo']}" if d["anio_max"]
               else "Sin año de registro", className="carta-ultimo"),
        html.P("Dónde se ha registrado", className="carta-sub"),
        dcc.Graph(figure=figures.carta_estados(d["estados"], color), config=theme.GRAPH_CONFIG,
                  style={"width": "100%"})
        if len(d["estados"]) else html.P("Solo registros en el mar.", className="carta-sub"),
        html.P("Registros por año", className="carta-sub"),
        dcc.Graph(figure=figures.carta_serie(d["serie"], color), config=theme.GRAPH_CONFIG,
                  style={"width": "100%"}),
        html.Div(className="carta-links", children=[
            html.A("Buscar en Naturalista →", target="_blank",
                   href=f"https://www.naturalista.mx/taxa/search?q={q}"),
            html.A("EncicloVida →", target="_blank",
                   href=f"https://enciclovida.mx/busquedas/resultados?nombre={q}"),
        ]),
    ])
    return carta, "carta-panel abierta"


# ================================================================ textos
def _b(x):
    return html.Strong(x)


def _dato_grupos(g, f, st):
    if g.empty:
        return ""
    if f.get("orden"):
        o = f["orden"]
        s = st[st["orden"] == o]
        if s.empty:
            return ""
        return [_b(theme.ORDEN_ES.get(o, o)), f" en tu selección: {len(s):,} especies, ",
                _b(f"{int(s['endemica'].sum())} endémicas"), " y ",
                _b(f"{int(s['fantasma'].sum())} fantasmas"), "."]
    top2 = g.head(2)
    pct = top2["especies"].sum() / g["especies"].sum()
    n1, n2 = (theme.ORDEN_ES.get(o, o).lower() for o in top2["orden"])
    return ["Los ", _b(n1), " y los ", _b(n2), f" son el {pct:.0%} de las especies. "
            "Los grandes y famosos son la minoría."]


def _dato_mapa(ag, metrica, f, k):
    if f.get("estado"):
        return ["En ", _b(f["estado"]), f" se han registrado {k['especies']:,} especies: ",
                _b(f"{k['endemicas']} solo existen en México"), " y ",
                _b(f"{k['fantasmas']} son fantasmas locales"),
                f" (nadie las ha registrado ahí desde antes de {data.UMBRAL_FANTASMA})."]
    ag = ag[ag["valor"] > 0].sort_values("valor", ascending=False)
    if ag.empty:
        return ""
    nombre = figures.METRICAS_MAPA[metrica].lower()
    alto, bajo = ag.iloc[0], ag.iloc[-1]
    return [_b(alto["estado"]), f" encabeza en {nombre} ({alto['valor']:,.0f}); ",
            _b(bajo["estado"]), f" está al final ({bajo['valor']:,.0f})."]


def _dato_riesgo(k):
    if not k["especies"]:
        return ""
    return [_b(f"{k['en_riesgo']:,} de {k['especies']:,}"),
            f" especies ({k['pct_riesgo']:.0f}%) están en la lista oficial de riesgo, y ",
            _b(f"{k['endemicas']:,}"), f" ({k['pct_endemicas']:.0f}%) no existen en ningún otro país."]


def _dato_cielo(st, f):
    if st.empty:
        return ""
    n, gh = len(st), int(st["fantasma"].sum())
    if f.get("cielo"):
        return ["Encerraste ", _b(f"{n} estrellas"), f": {gh} fantasmas, "
                f"{int(st['endemica'].sum())} endémicas y "
                f"{int((st['riesgo'] != 'Sin categoría').sum())} en riesgo. Todo el panel ya habla solo de ellas."]
    return [_b(f"{gh} de {n} especies"), f" ({gh / n:.0%}) no se han registrado desde antes de "
            f"{data.UMBRAL_FANTASMA}. Algunas pueden estar extintas; otras, simplemente olvidadas."]


def _dato_tiempo(d, f):
    d = d.dropna(subset=["anio"])
    if d.empty:
        return ""
    if f.get("tipo"):
        dec = int((d["anio"] // 10 * 10).value_counts().idxmax())
        return ["Los registros de tipo ", _b(f["tipo"].lower()), " se concentran en los ",
                _b(f"{dec}s"), f" ({len(d):,} con año conocido)."]
    col = d[d["tipo_registro"] == "Colección científica"]
    if col.empty:
        return ""
    dec_col = int((col["anio"] // 10 * 10).value_counts().idxmax())
    rec = d[d["anio"] >= 2010]
    if rec.empty:
        return ["Las colectas para museos de tu selección tuvieron su auge en los ", _b(f"{dec_col}s"),
                ". Y desde 2010 no hay ", _b("ni un solo registro"), ": nadie las está buscando."]
    obs = rec["tipo_registro"].isin(["Observación directa", "Fototrampeo y sensores"]).mean()
    return ["Las colectas para museos tuvieron su auge en los ", _b(f"{dec_col}s"),
            ". Desde 2010, el ", _b(f"{obs:.0%}"), " de los registros nuevos son fotos y "
            "observaciones de personas o cámaras trampa. Hoy el buscador puedes ser tú."]
