"""
Capa de datos del panel.

- Carga UNA vez el parquet limpio que produce etl/build_dataset.py.
- Expone `aplicar_filtros()` (filtrado cruzado) y funciones de agregación
  que consumen las figuras. Ninguna figura toca el DataFrame crudo.

Esquema normalizado (ver docs/03_arquitectura_datos.md):
    orden, familia, genero, especie  -> taxonomía válida (category)
    nombre_comun                     -> nombre común principal (category)
    estado                           -> entidad federativa (category, nulo = mar/sin dato)
    anio                             -> año del registro (Int16, nulo si se desconoce)
    tipo_registro                    -> colección / observación / fototrampeo / literatura
    riesgo                           -> categoría NOM-059 MÁS GRAVE de la especie (category)
    riesgo_parcial                   -> bool, solo algunas poblaciones/subespecies tienen esa categoría
    endemica                         -> bool, especie endémica de México
    iucn                             -> código Lista Roja UICN (LC, VU, EN, ...)
    institucion                      -> institución que aporta el registro
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from . import theme

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "processed" / "ejemplares.parquet"
GEOJSON = ROOT / "data" / "geo" / "mexico_estados.geojson"

# Una especie es "fantasma" si su último registro es anterior a este año.
UMBRAL_FANTASMA = 1990

# Estado inicial de la exploración (fuente única de verdad, vive en dcc.Store).
FILTROS_VACIOS: dict = {
    "orden": None,
    "estado": None,
    "anio": None,        # [año_min, año_max]   ← arrastre en la línea del tiempo
    "tipo": None,        # tipo de registro
    "riesgo": None,      # categoría NOM-059
    "cielo": None,       # [x0, x1, y0, y1]     ← caja dibujada en el cielo de especies
    "especie": None,     # especie con la carta abierta
}


@lru_cache(maxsize=1)
def cargar() -> pd.DataFrame:
    return pd.read_parquet(PARQUET)


@lru_cache(maxsize=1)
def geojson() -> dict:
    with open(GEOJSON, encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache(maxsize=1)
def colores_orden() -> dict[str, str]:
    """Color fijo por orden (identidad, no rango). Top-5 por nº de especies."""
    df = cargar()
    top = (df.groupby("orden", observed=True)["especie"].nunique()
             .sort_values(ascending=False).head(len(theme.CATEGORICAL)).index)
    return {o: c for o, c in zip(top, theme.CATEGORICAL)}


def color_de(orden: str) -> str:
    return colores_orden().get(orden, theme.OTHER)


@lru_cache(maxsize=1)
def rango_anios() -> tuple[int, int]:
    s = cargar()["anio"].dropna()
    return int(s.min()), int(s.max())


@lru_cache(maxsize=1)
def estados() -> list[str]:
    return sorted(f["properties"]["name"] for f in geojson()["features"])


# ------------------------------------------------------- estadísticas por especie
def stats_especies(df: pd.DataFrame) -> pd.DataFrame:
    """Una fila por especie, calculada SOBRE LOS DATOS FILTRADOS.

    Así "último registro" significa "último registro en tu selección": si se
    filtra Yucatán, aparecen los fantasmas *locales* de Yucatán.
    """
    if df.empty:
        return pd.DataFrame(columns=["especie", "registros", "primero", "ultimo", "n_estados",
                                     "orden", "familia", "nombre_comun", "riesgo",
                                     "endemica", "fantasma", "y"])
    g = df.groupby("especie", observed=True)
    st = g.agg(registros=("especie", "size"),
               primero=("anio", "min"),
               ultimo=("anio", "max"),
               n_estados=("estado", "nunique"),
               orden=("orden", "first"),
               familia=("familia", "first"),
               nombre_comun=("nombre_comun", "first"),
               riesgo=("riesgo", "first"),
               riesgo_parcial=("riesgo_parcial", "first"),
               endemica=("endemica", "first")).reset_index()
    for c in ["orden", "familia", "nombre_comun", "riesgo", "especie"]:
        st[c] = st[c].astype(str)
    st["fantasma"] = st["ultimo"].notna() & (st["ultimo"] < UMBRAL_FANTASMA)
    st["y"] = np.log10(st["registros"].astype(float))
    return st


def rareza(registros: int) -> str:
    for nombre, tope in theme.RAREZA:
        if registros <= tope:
            return nombre
    return theme.RAREZA[-1][0]


# ------------------------------------------------------------------ filtros
def especies_en_cielo(df: pd.DataFrame, f: dict) -> set[str] | None:
    """Especies dentro de la caja dibujada en el cielo (o None si no hay caja)."""
    if not f.get("cielo"):
        return None
    base = aplicar_filtros(df, f, excluir=("cielo", "especie"))
    st = stats_especies(base)
    x0, x1, y0, y1 = f["cielo"]
    m = st["ultimo"].between(x0, x1) & st["y"].between(y0, y1)
    return set(st.loc[m, "especie"])


def aplicar_filtros(df: pd.DataFrame, f: dict | None, excluir: tuple = (),
                    sp_cielo: set | None = None) -> pd.DataFrame:
    """Filtra `df` con el diccionario de filtros.

    `excluir` permite que una vista NO se filtre por su propia dimensión
    (patrón cross-filter), para que conserve el contexto.
    `sp_cielo` es el conjunto precalculado de especies de la caja del cielo.
    """
    if not f:
        return df
    m = pd.Series(True, index=df.index)
    for clave, col in [("orden", "orden"), ("estado", "estado"), ("tipo", "tipo_registro"),
                       ("riesgo", "riesgo"), ("especie", "especie")]:
        if f.get(clave) and clave not in excluir:
            m &= df[col] == f[clave]
    if f.get("anio") and "anio" not in excluir:
        a, b = f["anio"]
        m &= df["anio"].between(a, b)
    if f.get("cielo") and "cielo" not in excluir and sp_cielo is not None:
        m &= df["especie"].isin(sp_cielo)
    return df[m]


def describir_filtros(f: dict) -> list[tuple[str, str]]:
    """(clave, etiqueta legible) de los filtros activos, para los chips."""
    out = []
    if f.get("orden"):
        out.append(("orden", f"{theme.ORDEN_EMOJI.get(f['orden'], '🐾')} "
                             f"{theme.ORDEN_ES.get(f['orden'], f['orden'])}"))
    if f.get("estado"):
        out.append(("estado", f"📍 {f['estado']}"))
    if f.get("riesgo"):
        out.append(("riesgo", f"⚠️ {theme.RISK_SHORT.get(f['riesgo'], f['riesgo'])}"))
    if f.get("cielo"):
        x0, x1 = f["cielo"][:2]
        out.append(("cielo", f"✨ Selección del cielo ({x0:.0f}–{x1:.0f})"))
    if f.get("anio"):
        out.append(("anio", f"🗓️ {f['anio'][0]}–{f['anio'][1]}"))
    if f.get("tipo"):
        out.append(("tipo", f"🔎 {f['tipo']}"))
    if f.get("especie"):
        out.append(("especie", f"🃏 {f['especie']}"))
    return out


# -------------------------------------------------------------- agregados
def kpis(df: pd.DataFrame, st: pd.DataFrame) -> dict:
    n = len(st)
    return {
        "registros": len(df),
        "especies": n,
        "endemicas": int(st["endemica"].sum()) if n else 0,
        "en_riesgo": int((st["riesgo"] != "Sin categoría").sum()) if n else 0,
        "fantasmas": int(st["fantasma"].sum()) if n else 0,
        "pct_endemicas": st["endemica"].mean() * 100 if n else 0,
        "pct_riesgo": (st["riesgo"] != "Sin categoría").mean() * 100 if n else 0,
    }


def grupos(df: pd.DataFrame) -> pd.DataFrame:
    """Especies y registros por orden (mosaicos de la 'pandilla')."""
    t = (df.groupby("orden", observed=True)
           .agg(especies=("especie", "nunique"), registros=("especie", "size"))
           .reset_index())
    t["orden"] = t["orden"].astype(str)
    return t[t["especies"] > 0].sort_values("especies", ascending=False)


def por_estado(df: pd.DataFrame, metrica: str) -> pd.DataFrame:
    d = df.dropna(subset=["estado"])
    g = d.groupby("estado", observed=True)
    if metrica == "registros":
        s = g.size()
    elif metrica == "especies":
        s = g["especie"].nunique()
    elif metrica == "endemicas":
        s = d[d["endemica"]].groupby("estado", observed=True)["especie"].nunique()
    elif metrica == "riesgo":
        s = d[d["riesgo"] != "Sin categoría"].groupby("estado", observed=True)["especie"].nunique()
    elif metrica == "fantasmas":
        ult = d.groupby(["estado", "especie"], observed=True)["anio"].max()
        s = (ult < UMBRAL_FANTASMA).groupby(level=0, observed=True).sum()
    else:
        raise ValueError(metrica)
    return s.rename("valor").reset_index()


def por_anio(df: pd.DataFrame, color_por: str = "tipo") -> pd.DataFrame:
    d = df.dropna(subset=["anio"])
    if color_por == "tipo":
        grupo = d["tipo_registro"].astype(str)
    else:
        top = set(colores_orden())
        o = d["orden"].astype(str)
        grupo = o.where(o.isin(top), "Otros órdenes")
    return (d.assign(grupo=grupo).groupby(["anio", "grupo"], observed=True).size()
              .rename("registros").reset_index())


def ficha_especie(df_total: pd.DataFrame, especie: str) -> dict | None:
    d = df_total[df_total["especie"] == especie]
    if d.empty:
        return None
    anios = d["anio"].dropna()
    est = d.groupby("estado", observed=True).size().sort_values(ascending=False)
    est = est[est > 0]
    ult = d.dropna(subset=["anio"]).sort_values("anio")
    donde_ult = ult["estado"].dropna().astype(str).iloc[-1] if ult["estado"].notna().any() else "el mar"
    return {
        "especie": especie,
        "genero": str(d["genero"].iloc[0]),
        "familia": str(d["familia"].iloc[0]),
        "orden": str(d["orden"].iloc[0]),
        "nombre_comun": str(d["nombre_comun"].iloc[0]),
        "riesgo": str(d["riesgo"].iloc[0]),
        "riesgo_parcial": bool(d["riesgo_parcial"].iloc[0]),
        "iucn": str(d["iucn"].iloc[0]),
        "endemica": bool(d["endemica"].iloc[0]),
        "registros": len(d),
        "n_estados": len(est),
        "estados": est,
        "anio_min": int(anios.min()) if len(anios) else None,
        "anio_max": int(anios.max()) if len(anios) else None,
        "donde_ultimo": donde_ult,
        "serie": anios.astype(int).value_counts().sort_index(),
        "tipos": d["tipo_registro"].value_counts(),
        "rareza": rareza(len(d)),
    }
