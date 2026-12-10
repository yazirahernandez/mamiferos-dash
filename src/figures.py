"""
 
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from . import data, theme


def _vacio(msg: str = "Sin registros para esta combinación de filtros") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False, font=dict(color=theme.TEXT_2, size=14),
                       x=0.5, y=0.5, xref="paper", yref="paper")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def _escala(v: float, vmax: float) -> str:
    """Interpola la escala secuencial (noche → ámbar) en [0, vmax]."""
    if vmax <= 0:
        return theme.SEQUENTIAL[0][1]
    t = max(0.0, min(1.0, v / vmax))
    stops = theme.SEQUENTIAL
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0) if t1 > t0 else 0
            a = [int(c0[i:i + 2], 16) for i in (1, 3, 5)]
            b = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
            return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(a, b))
    return stops[-1][1]


# ============================================================ 1. Mapa hexagonal
# Cartograma de mosaicos: cada estado es un hexágono del mismo tamaño, así
# Tlaxcala pesa visualmente lo mismo que Chihuahua (el área no distorsiona).
# (abreviatura, columna, fila) — filas impares desplazadas medio hexágono.
HEX = {
    "Baja California": ("BC", 0, 0), "Sonora": ("SON", 1, 0), "Chihuahua": ("CHH", 2, 0),
    "Coahuila": ("COA", 3, 0), "Nuevo León": ("NL", 4, 0),
    "Baja California Sur": ("BCS", 0, 1), "Sinaloa": ("SIN", 1, 1), "Durango": ("DGO", 2, 1),
    "Zacatecas": ("ZAC", 3, 1), "Tamaulipas": ("TAM", 4, 1),
    "Nayarit": ("NAY", 1, 2), "Aguascalientes": ("AGS", 2, 2), "San Luis Potosí": ("SLP", 3, 2),
    "Hidalgo": ("HGO", 4, 2), "Veracruz": ("VER", 5, 2), "Yucatán": ("YUC", 7, 2),
    "Jalisco": ("JAL", 1, 3), "Guanajuato": ("GTO", 2, 3), "Querétaro": ("QRO", 3, 3),
    "Tlaxcala": ("TLX", 4, 3), "Tabasco": ("TAB", 5, 3), "Campeche": ("CAM", 6, 3),
    "Quintana Roo": ("ROO", 7, 3),
    "Colima": ("COL", 1, 4), "Michoacán": ("MICH", 2, 4), "México": ("MEX", 3, 4),
    "Puebla": ("PUE", 4, 4), "Chiapas": ("CHIS", 5, 4),
    "Guerrero": ("GRO", 1, 5), "Morelos": ("MOR", 2, 5), "Ciudad de México": ("CDMX", 3, 5),
    "Oaxaca": ("OAX", 4, 5),
}
_R = 0.56  # radio del hexágono


def _hex_xy(col: int, fila: int) -> tuple[float, float]:
    x = col * math.sqrt(3) * _R * 1.02 + (fila % 2) * math.sqrt(3) * _R * 0.51
    y = -fila * 1.5 * _R * 1.02
    return x, y


def _hex_path(cx: float, cy: float) -> tuple[list, list]:
    ang = [math.radians(60 * k + 30) for k in range(7)]
    return [cx + _R * math.cos(a) for a in ang], [cy + _R * math.sin(a) for a in ang]


METRICAS_MAPA = {
    "especies": "Especies",
    "endemicas": "Endémicas",
    "riesgo": "En riesgo",
    "fantasmas": "Fantasmas",
    "registros": "Registros",
}


def mapa_hex(agg: pd.DataFrame, filtros: dict, metrica: str) -> go.Figure:
    vals = dict(zip(agg["estado"].astype(str), agg["valor"])) if not agg.empty else {}
    vmax = max(vals.values()) if vals else 0
    sel = filtros.get("estado")
    fig = go.Figure()
    cx, cy, txt, hov, ids = [], [], [], [], []
    for nombre, (abbr, col, fila) in HEX.items():
        x, y = _hex_xy(col, fila)
        v = vals.get(nombre, 0)
        xs, ys = _hex_path(x, y)
        es_sel = nombre == sel
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", fill="toself", hoverinfo="skip",
            fillcolor=_escala(v, vmax),
            line=dict(color=theme.ACCENT if es_sel else theme.BG, width=4 if es_sel else 2),
            showlegend=False,
        ))
        cx.append(x); cy.append(y); ids.append(nombre)
        oscuro = vmax and v / vmax > 0.55
        color_txt = theme.BG if oscuro else theme.TEXT
        txt.append(f"<b>{abbr}</b><br><span style='font-size:11px'>{v:,.0f}</span>")
        hov.append(f"<b>{nombre}</b><br>{METRICAS_MAPA[metrica]}: {v:,.0f}"
                   f"<br><i>Clic para explorar este estado</i>")
        fig.add_annotation(x=x, y=y, text=txt[-1], showarrow=False,
                           font=dict(color=color_txt, size=12, family=theme.FONT_BODY))
    # Capa de clic/hover: un marcador invisible grande en el centro de cada hexágono
    fig.add_trace(go.Scatter(
        x=cx, y=cy, mode="markers", customdata=ids, hovertext=hov, hoverinfo="text",
        marker=dict(size=46, color="rgba(0,0,0,0)", symbol="hexagon"),
        showlegend=False,
    ))
    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1)
    # Sin altura fija: la define el CSS (.g-hex) para adaptarse a móvil.
    fig.update_layout(autosize=True, margin=dict(l=0, r=0, t=0, b=0), uirevision="hex")
    return fig


# ======================================================== 2. Waffle de riesgo
def waffle_riesgo(st: pd.DataFrame, filtros: dict, columnas: int = 36) -> go.Figure:
    """Cada cuadro es UNA especie. Sólido = endémica; contorno = también vive fuera."""
    if st.empty:
        return _vacio()
    orden_r = {c: i for i, c in enumerate(reversed(theme.RISK_ORDER))}   # más grave primero
    d = st.assign(_r=st["riesgo"].map(orden_r), _e=~st["endemica"]) \
          .sort_values(["_r", "_e", "registros"], ascending=[True, True, False]) \
          .reset_index(drop=True)
    d["col"] = d.index % columnas
    d["fila"] = -(d.index // columnas)
    sel_sp, sel_r = filtros.get("especie"), filtros.get("riesgo")
    fig = go.Figure()
    for endem, simbolo in [(True, "square"), (False, "square-open")]:
        s = d[d["endemica"] == endem]
        if s.empty:
            continue
        cols = [_rgba(theme.RISK_COLORS[r], 0.25 if (sel_r and r != sel_r) else 1)
                for r in s["riesgo"]]
        nombres = [(nc[:1].upper() + nc[1:]) if nc else sp for sp, nc in zip(s["especie"], s["nombre_comun"])]
        fig.add_trace(go.Scatter(
            x=s["col"], y=s["fila"], mode="markers",
            marker=dict(symbol=simbolo, size=13, color=cols,
                        line=dict(width=2, color=cols)),
            customdata=np.stack([s["especie"], nombres, s["riesgo"].map(theme.RISK_SHORT),
                                 np.where(s["endemica"], "Endémica de México", "También vive fuera"),
                                 np.where(s["riesgo_parcial"], "<br>Solo algunas poblaciones tienen esta categoría", "")],
                                axis=1),
            hovertemplate="<b>%{customdata[1]}</b><br><i>%{customdata[0]}</i>"
                          "<br>%{customdata[2]} · %{customdata[3]}%{customdata[4]}"
                          "<br><i>Clic para ver su carta</i><extra></extra>",
            showlegend=False,
        ))
    if sel_sp and sel_sp in set(d["especie"]):
        r = d[d["especie"] == sel_sp].iloc[0]
        fig.add_trace(go.Scatter(x=[r["col"]], y=[r["fila"]], mode="markers", hoverinfo="skip",
                                 marker=dict(symbol="square-open", size=22,
                                             line=dict(width=3, color=theme.TEXT)),
                                 showlegend=False))
    fig.update_xaxes(visible=False, fixedrange=True, range=[-1, columnas])
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1)
    filas = int(-d["fila"].min()) + 1
    fig.update_layout(height=max(160, 24 * filas + 20), margin=dict(l=0, r=0, t=0, b=0),
                      uirevision="waffle")
    return fig


# ==================================================== 3. Cielo de especies
_rng = np.random.default_rng(7)
_FONDO = (_rng.uniform(1795, 2030, 180), _rng.uniform(-0.2, 4.9, 180), _rng.uniform(1, 3.2, 180))


def cielo(st: pd.DataFrame, filtros: dict) -> go.Figure:
    """Cada estrella es una especie: x = último año registrado, y = nº de registros
    (escala logarítmica), tamaño = estados donde se ha registrado, color = NOM-059,
    forma ★ = endémica. A la izquierda de 1990, la 'zona fantasma'."""
    st = st.dropna(subset=["ultimo"])
    if st.empty:
        return _vacio()
    fig = go.Figure()
    # Estrellas decorativas de fondo (no son datos)
    fig.add_trace(go.Scatter(x=_FONDO[0], y=_FONDO[1], mode="markers", hoverinfo="skip",
                             marker=dict(size=_FONDO[2], color="rgba(236,230,217,0.18)"),
                             showlegend=False))
    fig.add_vrect(x0=1790, x1=data.UMBRAL_FANTASMA, fillcolor="#A08BE0", opacity=0.07,
                  line_width=0, layer="below")
    fig.add_annotation(x=1800, y=4.75, xanchor="left", showarrow=False,
                       text=f"👻 ZONA FANTASMA · sin registros desde antes de {data.UMBRAL_FANTASMA}",
                       font=dict(color="#C9BCF2", size=12))
    sel_sp = filtros.get("especie")
    for endem, simbolo, nombre in [(False, "circle", "También vive fuera"),
                                   (True, "star", "Endémica ★")]:
        s = st[st["endemica"] == endem]
        if s.empty:
            continue
        nombres = [(nc[:1].upper() + nc[1:]) if nc else sp for sp, nc in zip(s["especie"], s["nombre_comun"])]
        fig.add_trace(go.Scatter(
            x=s["ultimo"], y=s["y"], mode="markers", name=nombre,
            marker=dict(symbol=simbolo,
                        size=6 + 3.2 * np.sqrt(s["n_estados"].clip(lower=1)),
                        color=[theme.RISK_COLORS[r] if r != "Sin categoría" else "#DCD6C8"
                               for r in s["riesgo"]],
                        opacity=[0.55 if f else 0.95 for f in s["fantasma"]],
                        line=dict(width=0)),
            customdata=np.stack([s["especie"], nombres, s["registros"], s["n_estados"],
                                 s["riesgo"].map(theme.RISK_SHORT), s["ultimo"].astype(int)], axis=1),
            hovertemplate="<b>%{customdata[1]}</b><br><i>%{customdata[0]}</i>"
                          "<br>Último registro: %{customdata[5]}"
                          "<br>%{customdata[2]:,} registros en %{customdata[3]} estados"
                          "<br>%{customdata[4]}<br><i>Clic: ver carta · Arrastra: seleccionar zona</i>"
                          "<extra></extra>",
        ))
        if sel_sp and sel_sp in set(s["especie"]):
            r = s[s["especie"] == sel_sp].iloc[0]
            fig.add_annotation(x=r["ultimo"], y=r["y"], ax=40, ay=-40, showarrow=True,
                               arrowcolor=theme.ACCENT, arrowwidth=1.5,
                               text=f"<b>{(r['nombre_comun'] or r['especie'])}</b>",
                               font=dict(color=theme.ACCENT, size=12),
                               bgcolor=theme.SURFACE_2, bordercolor=theme.ACCENT)
    c = filtros.get("cielo")
    fig.update_layout(
        selections=[dict(type="rect", xref="x", yref="y", x0=c[0], x1=c[1], y0=c[2], y1=c[3],
                         line=dict(color=theme.ACCENT, width=1.5, dash="dot"), opacity=0.35)] if c else [],
        dragmode="select", height=520, uirevision="cielo",
        legend=dict(orientation="h", y=-0.12, x=0),
        xaxis=dict(range=[1795, 2030], gridcolor="rgba(34,52,62,0.5)", title="Año del último registro"),
        yaxis=dict(range=[-0.25, 4.95], gridcolor="rgba(34,52,62,0.5)", title="Registros (escala log)",
                   tickvals=[0, 1, 2, 3, 4], ticktext=["1", "10", "100", "1 mil", "10 mil"]),
        margin=dict(l=10, r=10, t=10, b=10),
        activeselection=dict(fillcolor=theme.ACCENT, opacity=0.12),
        newselection=dict(line=dict(color=theme.ACCENT, width=1, dash="dot")),
    )
    return fig


# ============================================================ 4. Línea del tiempo
def linea_tiempo(serie: pd.DataFrame, filtros: dict, color_por: str = "tipo") -> go.Figure:
    if serie.empty:
        return _vacio()
    fig = go.Figure()
    if color_por == "tipo":
        grupos_, color = theme.TIPO_ORDER, theme.TIPO_COLORS.get
        nombre = lambda g: g
    else:
        grupos_, color = list(data.colores_orden()) + ["Otros órdenes"], data.color_de
        nombre = lambda g: theme.ORDEN_ES.get(g, g)
    for g in grupos_:
        s = serie[serie["grupo"] == g]
        if s.empty:
            continue
        fig.add_bar(x=s["anio"], y=s["registros"], name=nombre(g),
                    marker=dict(color=color(g), line=dict(width=0)),
                    hovertemplate="<b>%{x}</b> · " + nombre(g) + "<br>%{y:,} registros<extra></extra>")
    rango = filtros.get("anio")
    ymax = serie.groupby("anio")["registros"].sum().max()
    fig.update_layout(
        selections=[dict(type="rect", xref="x", yref="y", x0=rango[0] - 0.5, x1=rango[1] + 0.5,
                         y0=0, y1=ymax * 1.05, line=dict(color=theme.ACCENT, width=1.5, dash="dot"),
                         opacity=0.35)]
        if rango else [],
        barmode="stack", bargap=0.05, height=340, dragmode="select", selectdirection="h",
        legend=dict(orientation="h", y=1.1, x=0, font=dict(size=12)),
        xaxis=dict(title=None, showgrid=False),
        yaxis=dict(title="Registros por año", gridcolor=theme.GRID, automargin=True),
        margin=dict(l=10, r=10, t=40, b=10), uirevision="tiempo",
        newselection=dict(line=dict(color=theme.ACCENT, width=1, dash="dot")),
        activeselection=dict(fillcolor=theme.ACCENT, opacity=0.15),
    )
    return fig


# ============================================================ 5. Carta: mini gráficos
def carta_estados(estados: pd.Series, color: str) -> go.Figure:
    s = estados.head(6)
    fig = go.Figure(go.Bar(
        y=s.index.astype(str), x=s.values, orientation="h", marker=dict(color=color),
        text=[f"{v:,}" for v in s.values], textposition="outside",
        textfont=dict(color=theme.TEXT_2, size=10), cliponaxis=False,
        hovertemplate="<b>%{y}</b>: %{x:,} registros<extra></extra>"))
    fig.update_layout(height=max(110, 20 * len(s) + 10), xaxis=dict(visible=False),
                      yaxis=dict(autorange="reversed", showgrid=False, automargin=True,
                                 tickfont=dict(size=10)),
                      margin=dict(l=0, r=36, t=0, b=0))
    return fig


def carta_serie(serie: pd.Series, color: str) -> go.Figure:
    fig = go.Figure(go.Bar(x=serie.index, y=serie.values, marker=dict(color=color),
                           hovertemplate="%{x}: %{y} registros<extra></extra>"))
    fig.add_vrect(x0=1790, x1=data.UMBRAL_FANTASMA, fillcolor="#A08BE0", opacity=0.08, line_width=0)
    fig.update_layout(height=90, bargap=0.1,
                      xaxis=dict(showgrid=False, tickfont=dict(size=9), range=[1880, 2027]),
                      yaxis=dict(visible=False), margin=dict(l=0, r=0, t=0, b=0))
    return fig
