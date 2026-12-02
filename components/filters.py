"""Filtros del dashboard en el sidebar. Devuelven el subconjunto de viviendas que cumple todos los filtros."""

import math

import pandas as pd
import streamlit as st

from core.labels import NEIGHBORHOOD_NAMES

# Claves de los widgets en st.session_state (sirven para restablecer los filtros y para las pruebas).
KEYS = {
    "vecindario": "filtro_vecindario",
    "anio_construccion": "filtro_anio_construccion",
    "calidad": "filtro_calidad",
    "anio_venta": "filtro_anio_venta",
    "precio": "filtro_precio",
}


def _restablecer() -> None:
    # Al borrar las claves, cada widget vuelve a su valor por defecto en la siguiente ejecución.
    for key in KEYS.values():
        st.session_state.pop(key, None)


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Dibuja los filtros en el sidebar y devuelve las filas de `df` que los cumplen."""
    anio_min, anio_max = int(df["YearBuilt"].min()), int(df["YearBuilt"].max())
    venta_min, venta_max = int(df["YrSold"].min()), int(df["YrSold"].max())
    # Precio en miles de USD, redondeado a múltiplos de 5 para que el slider sea cómodo.
    precio_min = int(math.floor(df["SalePrice"].min() / 5000) * 5)
    precio_max = int(math.ceil(df["SalePrice"].max() / 5000) * 5)

    with st.sidebar:
        st.header("Filtros")
        vecindarios = st.multiselect(
            "Vecindario",
            options=sorted(df["Neighborhood"].unique(), key=lambda c: NEIGHBORHOOD_NAMES.get(c, c)),
            format_func=lambda c: NEIGHBORHOOD_NAMES.get(c, c),
            placeholder="Todos",
            key=KEYS["vecindario"],
        )
        anios = st.slider("Año de construcción", anio_min, anio_max, (anio_min, anio_max), key=KEYS["anio_construccion"])
        calidad = st.slider(
            "Calidad general", 1, 10, (1, 10), key=KEYS["calidad"],
            help="Calificación de materiales y acabados: 1 = muy mala, 10 = excelente.",
        )
        venta = st.slider("Año de venta", venta_min, venta_max, (venta_min, venta_max), key=KEYS["anio_venta"])
        precio = st.slider(
            "Precio de venta (miles de USD)", precio_min, precio_max, (precio_min, precio_max),
            step=5, format="$%dk", key=KEYS["precio"],
        )
        st.button("Restablecer filtros", icon=":material/restart_alt:", on_click=_restablecer, width="stretch")

    mask = (
        df["YearBuilt"].between(*anios)
        & df["OverallQual"].between(*calidad)
        & df["YrSold"].between(*venta)
        & df["SalePrice"].between(precio[0] * 1000, precio[1] * 1000)
    )
    if vecindarios:  # Sin selección = todos los vecindarios
        mask &= df["Neighborhood"].isin(vecindarios)
    return df[mask]
