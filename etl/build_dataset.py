"""
ETL: SNIB mamíferos (SQLite) → data/processed/ejemplares.parquet

Uso:
    python etl/build_dataset.py ruta/a/mamiferos.20260301.sqlite.zip
    python etl/build_dataset.py ruta/a/mamiferos.sqlite

Pasos
  1. Extract   : descomprime el .zip (si aplica) y abre la base SQLite.
  2. Inspect   : detecta la tabla de ejemplares y mapea columnas (ALIAS).
  3. Transform : filtra a México y a registros identificados a especie,
                 normaliza estados, años, NOM-059 y endemismo.
  4. Load      : escribe un parquet compacto (tipos category) y un perfil de
                 calidad de datos en data/processed/perfil_calidad.json.

El parquet resultante es lo ÚNICO que lee la aplicación (ver src/data.py).
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
GEO = ROOT / "data" / "geo" / "mexico_estados.geojson"

# Columna lógica → posibles nombres en la fuente (el primero que exista gana)
ALIAS = {
    "clase":       ["clasevalida", "clase"],
    "orden":       ["ordenvalido", "orden"],
    "familia":     ["familiavalida", "familia"],
    "genero":      ["generovalido", "genero"],
    "especie":     ["especievalida", "especievalidabusqueda", "especie"],
    "estado":      ["estadomapa", "estado"],
    "pais":        ["paismapa", "pais"],
    "anio":        ["aniocolecta", "anio"],
    "nom059":      ["nom059", "categorianom059"],
    "endemismo":   ["endemismo", "endemismovalido", "categoriaresidenciavalida"],
    "institucion": ["institucion"],
    "procedencia": ["procedenciaejemplar"],
    "fosil":       ["ejemplarfosil"],
    "nombrecomun": ["nombrecomun"],
    "iucn":        ["iucn"],
}
OBLIGATORIAS = ["orden", "familia", "genero", "especie", "estado", "anio"]

ANIO_MIN, ANIO_MAX = 1800, 2026


# ------------------------------------------------------------------ utilidades
def sin_acentos(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(c for c in s if not unicodedata.combining(c)).upper().strip()


def mapa_estados() -> dict[str, str]:
    """Clave normalizada (sin acentos, mayúsculas) → nombre del GeoJSON."""
    gj = json.loads(GEO.read_text(encoding="utf-8"))
    nombres = [f["properties"]["name"] for f in gj["features"]]
    m = {sin_acentos(n): n for n in nombres}
    # Variantes oficiales largas / históricas que aparecen en el SNIB
    m.update({
        "DISTRITO FEDERAL": "Ciudad de México",
        "CDMX": "Ciudad de México",
        "ESTADO DE MEXICO": "México",
        "MEXICO": "México",
        "COAHUILA DE ZARAGOZA": "Coahuila",
        "MICHOACAN DE OCAMPO": "Michoacán",
        "VERACRUZ DE IGNACIO DE LA LLAVE": "Veracruz",
        "VERACRUZ-LLAVE": "Veracruz",
    })
    return m


# Orden de gravedad de la NOM-059 (0 = sin categoría … 4 = probablemente extinta)
SEVERIDAD = {"Sin categoría": 0, "Sujeta a protección especial": 1, "Amenazada": 2,
             "En peligro de extinción": 3, "Probablemente extinta": 4}


def normaliza_riesgo(v) -> str:
    s = sin_acentos(v) if v is not None and str(v).strip() else ""
    if not s or s in {"NA", "N/A", "NO", "NINGUNA", "SIN CATEGORIA", "NONE", "NAN"}:
        return "Sin categoría"
    if "EXTINT" in s or re.search(r"\(E\)", s):
        return "Probablemente extinta"
    if "PELIGRO" in s or re.search(r"\(P\)", s):
        return "En peligro de extinción"
    if "AMENAZ" in s or re.search(r"\(A\)", s):
        return "Amenazada"
    if "PROTECCION" in s or re.search(r"\(PR\)", s):
        return "Sujeta a protección especial"
    return "Sin categoría"


TIPO_REGISTRO = {
    "PRESERVEDSPECIMEN": "Colección científica",
    "MATERIALSAMPLE": "Colección científica",
    "LIVINGSPECIMEN": "Colección científica",
    "MATERIALCITATION": "Cita en literatura",
    "HUMANOBSERVATION": "Observación directa",
    "MACHINEOBSERVATION": "Fototrampeo y sensores",
}


def nombre_comun(v) -> str:
    """El SNIB trae varios nombres separados por coma; se elige el primero
    compuesto (más específico que 'murciélago' o 'ratón' a secas)."""
    if v is None or not str(v).strip():
        return ""
    nombres = [n.strip() for n in str(v).split(",") if n.strip() and "(" not in n]
    if not nombres:
        return ""
    compuestos = [n for n in nombres if " " in n]
    return (compuestos or nombres)[0]


def normaliza_iucn(v) -> str:
    m = re.search(r"\((LC|NT|VU|EN|CR|EW|EX|DD)\)", str(v or ""))
    return m.group(1) if m else "NE"


def normaliza_endemismo(v) -> bool:
    """True si el registro dice "Endémica". En el corte 2026-03-01 la columna solo
    trae "Endémica" o vacío; la regla de cuasi-/semi-endémica queda por si un corte
    futuro las incluye."""
    s = sin_acentos(v) if v is not None else ""
    if not s:
        return False
    if s.startswith("NO") or "CUASI" in s or "SEMI" in s:
        return False
    return "ENDEMIC" in s


# ---------------------------------------------------------------------- pasos
def extraer(ruta: Path) -> Path:
    if ruta.suffix.lower() == ".zip":
        RAW.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ruta) as z:
            miembros = [m for m in z.namelist() if m.lower().endswith((".sqlite", ".db", ".sqlite3"))]
            if not miembros:
                raise SystemExit(f"El zip no contiene una base SQLite: {z.namelist()[:10]}")
            z.extract(miembros[0], RAW)
            return RAW / miembros[0]
    return ruta


def inspeccionar(con: sqlite3.Connection) -> tuple[str, dict[str, str]]:
    # La base es SpatiaLite: algunas tablas virtuales fallan sin la extensión,
    # así que se elige la tabla que contiene la columna de especie válida.
    tablas = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
    candidatas = {}
    for t in tablas:
        try:
            cols_t = [r[1].lower() for r in con.execute(f'PRAGMA table_info("{t}")')]
            if "especievalida" in cols_t or "especie" in cols_t:
                candidatas[t] = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        except sqlite3.OperationalError:
            continue
    conteos = candidatas
    tabla = max(conteos, key=conteos.get)
    cols = [r[1] for r in con.execute(f'PRAGMA table_info("{tabla}")')]
    low = {c.lower(): c for c in cols}
    mapeo = {}
    for logica, candidatos in ALIAS.items():
        for c in candidatos:
            if c in low:
                mapeo[logica] = low[c]
                break
    faltan = [c for c in OBLIGATORIAS if c not in mapeo]
    print(f"Tablas: {conteos}\nTabla elegida: {tabla} ({len(cols)} columnas)")
    print("Mapeo:", json.dumps(mapeo, ensure_ascii=False, indent=1))
    if faltan:
        raise SystemExit(f"Faltan columnas obligatorias {faltan}. Columnas disponibles: {cols}")
    return tabla, mapeo


def transformar(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    perfil = {"filas_fuente": len(df)}

    # Solo mamíferos (por si la base trae otros grupos) y solo México
    if "clase" in df:
        df = df[df["clase"].fillna("").str.upper().str.contains("MAMMALIA")]
    if "pais" in df:
        df = df[df["pais"].map(sin_acentos).isin({"MEXICO", "MEXICO (MX)", "MX"})]
    perfil["filas_mexico"] = len(df)

    # Fuera fósiles: el panel habla de fauna actual
    if "fosil" in df:
        fos = df["fosil"].fillna("").str.upper().eq("SI")
        if "procedencia" in df:
            fos |= df["procedencia"].fillna("").str.upper().eq("FOSSILSPECIMEN")
        perfil["filas_fosiles"] = int(fos.sum())
        df = df[~fos].copy()

    # Identificación a nivel especie (binomio: "Género epíteto")
    df["especie"] = df["especie"].fillna("").str.strip()
    binomio = df["especie"].str.split().str.len() >= 2
    perfil["filas_sin_especie"] = int((~binomio).sum())
    df = df[binomio].copy()
    # Subespecies → especie (primeras dos palabras). Antes de recortar se marca qué
    # registros estaban identificados a nivel especie (2 palabras): sirve para el
    # endemismo, que el SNIB asigna al taxón especie.
    df["_nivel_sp"] = df["especie"].str.split().str.len() == 2
    perfil["filas_subespecie"] = int((~df["_nivel_sp"]).sum())
    df["especie"] = df["especie"].str.split().str[:2].str.join(" ")

    # Estados
    m = mapa_estados()
    est = df["estado"].map(lambda v: m.get(sin_acentos(v)) if pd.notna(v) else None)
    perfil["filas_sin_estado"] = int(est.isna().sum())   # mayormente registros marinos
    perfil["estados_no_reconocidos"] = sorted(
        df.loc[est.isna() & df["estado"].notna(), "estado"].astype(str).unique().tolist())[:30]
    df["estado"] = est

    # Años
    anio = pd.to_numeric(df["anio"], errors="coerce")
    anio = anio.where(anio.between(ANIO_MIN, ANIO_MAX))
    perfil["filas_sin_anio"] = int(anio.isna().sum())
    df["anio"] = anio.astype("Int16")

    # Riesgo y endemismo son atributos de la ESPECIE, pero el SNIB los asigna por
    # nombre válido, que a veces es una SUBESPECIE. Al agrupar subespecies en su
    # especie, 46 especies quedan con varias categorías NOM-059 y 91 con valores
    # de endemismo distintos. Reglas (ver bitácora de decisiones):
    #   riesgo   -> la categoría MÁS GRAVE entre sus registros (principio precautorio:
    #               si alguna población está protegida, la especie cuenta en riesgo)
    #   riesgo_parcial -> True si no todos sus registros comparten esa categoría
    #               (p. ej. solo una subespecie de isla está protegida)
    #   endemica -> el valor de sus registros identificados a nivel ESPECIE (2 palabras):
    #               el SNIB asigna el endemismo al taxón; una subespecie endémica no
    #               hace endémica a toda la especie, y una subespecie con el campo
    #               vacío no le quita el endemismo. Si la especie solo tiene registros
    #               de subespecie, se usa el valor más frecuente.
    #   iucn, nombre_comun -> valor más frecuente (la UICN evalúa a nivel especie)
    df["riesgo"] = df["nom059"].map(normaliza_riesgo) if "nom059" in df else "Sin categoría"
    df["endemica"] = df["endemismo"].map(normaliza_endemismo) if "endemismo" in df else False
    df["iucn"] = df["iucn"].map(normaliza_iucn) if "iucn" in df else "NE"
    df["nombre_comun"] = df["nombrecomun"].map(nombre_comun) if "nombrecomun" in df else ""
    df["_sev"] = df["riesgo"].map(SEVERIDAD)
    moda = lambda s: s.mode().iat[0] if not s.mode().empty else s.iat[0]
    no_vacio = lambda s: moda(s[s != ""]) if (s != "").any() else ""
    por_sp = df.groupby("especie").agg(
        _sev=("_sev", "max"), _nsev=("_sev", "nunique"),
        endemica=("endemica", moda),
        iucn=("iucn", moda), nombre_comun=("nombre_comun", no_vacio))
    end_sp = df[df["_nivel_sp"]].groupby("especie")["endemica"].agg(moda)
    por_sp.loc[end_sp.index, "endemica"] = end_sp
    por_sp["riesgo"] = por_sp["_sev"].map({v: k for k, v in SEVERIDAD.items()})
    por_sp["riesgo_parcial"] = por_sp["_nsev"] > 1
    perfil["especies_con_varias_categorias_nom059"] = int(por_sp["riesgo_parcial"].sum())
    df = (df.drop(columns=["riesgo", "endemica", "iucn", "nombre_comun", "_sev", "_nivel_sp"])
            .join(por_sp[["riesgo", "riesgo_parcial", "endemica", "iucn", "nombre_comun"]], on="especie"))

    proc = df["procedencia"].fillna("").map(sin_acentos) if "procedencia" in df else pd.Series("", index=df.index)
    df["tipo_registro"] = proc.map(TIPO_REGISTRO).fillna("Sin dato")

    for c in ["orden", "familia", "genero"]:
        df[c] = df[c].fillna("Sin determinar").str.strip().str.capitalize()
    df["institucion"] = df.get("institucion", pd.Series("s/d", index=df.index)).fillna("s/d")

    cols = ["orden", "familia", "genero", "especie", "nombre_comun", "estado", "anio",
            "tipo_registro", "riesgo", "riesgo_parcial", "endemica", "iucn", "institucion"]
    df = df[cols].reset_index(drop=True)
    for c in ["orden", "familia", "genero", "especie", "nombre_comun", "estado",
              "tipo_registro", "riesgo", "iucn", "institucion"]:
        df[c] = df[c].astype("category")
    df["endemica"] = df["endemica"].astype(bool)
    df["riesgo_parcial"] = df["riesgo_parcial"].astype(bool)

    sp = df.drop_duplicates("especie")
    perfil.update({
        "filas_final": len(df),
        "especies": int(df["especie"].nunique()),
        "generos": int(df["genero"].nunique()),
        "familias": int(df["familia"].nunique()),
        "ordenes": int(df["orden"].nunique()),
        "especies_endemicas": int(sp["endemica"].sum()),
        "especies_por_riesgo": sp["riesgo"].value_counts().to_dict(),
        "rango_anios": [int(df["anio"].min()), int(df["anio"].max())],
        "registros_por_tipo": df["tipo_registro"].value_counts().to_dict(),
        "especies_por_orden": df.groupby("orden", observed=True)["especie"].nunique()
                                .sort_values(ascending=False).to_dict(),
    })
    return df, perfil


def main(ruta: str) -> None:
    sqlite_path = extraer(Path(ruta))
    con = sqlite3.connect(sqlite_path)
    tabla, mapeo = inspeccionar(con)
    select = ", ".join(f'"{src}" AS "{dst}"' for dst, src in mapeo.items())
    df = pd.read_sql_query(f'SELECT {select} FROM "{tabla}"', con)
    con.close()

    df, perfil = transformar(df)
    perfil["tabla_fuente"] = tabla
    perfil["mapeo_columnas"] = mapeo

    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / "ejemplares.parquet", index=False, compression="zstd")
    (OUT / "perfil_calidad.json").write_text(
        json.dumps(perfil, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(perfil, ensure_ascii=False, indent=2, default=str))
    print(f"\n✔ {OUT / 'ejemplares.parquet'}  "
          f"({(OUT / 'ejemplares.parquet').stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
