"""Fila de indicadores clave (KPIs) del dashboard."""

import pandas as pd
import streamlit as st


def _precio_pie2(df: pd.DataFrame) -> float:
    # Precio por pie² de área habitable (GrLivArea); se usa la mediana para no depender de casas extremas.
    return (df["SalePrice"] / df["GrLivArea"]).median()


def _delta(valor: float, referencia: float) -> str:
    return f"{(valor / referencia - 1):+.1%} vs. total"


def kpi_row(filtrado: pd.DataFrame, total: pd.DataFrame) -> None:
    """Muestra 4 KPIs del subconjunto filtrado. Si hay filtros activos, compara contra el total."""
    hay_filtro = len(filtrado) < len(total)
    indicadores = [
        ("Número de ventas", len(filtrado), len(total), "{:,.0f}",
         "Viviendas vendidas que cumplen los filtros."),
        ("Precio mediano", filtrado["SalePrice"].median(), total["SalePrice"].median(), "${:,.0f}",
         "La mitad de las viviendas se vendió por debajo de este precio y la otra mitad por encima."),
        ("Precio promedio", filtrado["SalePrice"].mean(), total["SalePrice"].mean(), "${:,.0f}",
         "Suma de precios dividida entre el número de ventas. Lo elevan las casas muy caras."),
        ("Precio por pie²", _precio_pie2(filtrado), _precio_pie2(total), "${:,.0f}",
         "Precio mediano por pie² de área habitable (sin sótano)."),
    ]
    for col, (nombre, valor, ref, fmt, ayuda) in zip(st.columns(len(indicadores)), indicadores):
        col.metric(
            nombre, fmt.format(valor), delta=_delta(valor, ref) if hay_filtro else None,
            # Gris: que un precio suba o baje con el filtro no es ni bueno ni malo.
            delta_color="off", help=ayuda, border=True,
        )
