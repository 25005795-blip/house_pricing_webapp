"""Gráficos del dashboard. Cada función recibe un DataFrame y devuelve una figura de plotly lista para mostrar.

Estilo común: un solo color (el primario de la app), marcas delgadas, rejilla tenue y tooltip en cada marca.
Los títulos van en la página (st.subheader), no dentro de la figura.
"""

import pandas as pd
import plotly.graph_objects as go

from core.labels import (
    CATEGORY_LABELS, FEATURE_LABELS, MISSING_LABEL, NEIGHBORHOOD_NAMES, QUALITY_COLUMNS, QUALITY_LABELS,
)

PRIMARIO = "#A48C5C"   # dorado del logo de Universidad Galileo (contraste 3.2:1 sobre blanco, válido para gráficos)
NEGATIVO = "#4A4A4A"   # gris carbón (el negro del logo, aclarado) solo para relaciones negativas
TEXTO = "#191919"
TEXTO_SECUNDARIO = "#666666"
REJILLA = "#E9E9E9"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _estilo(fig: go.Figure, alto: int = 380, eje_x: str = "", eje_y: str = "") -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=alto,
        margin=dict(l=8, r=8, t=24, b=8),
        font=dict(color=TEXTO_SECUNDARIO, size=13),
        hoverlabel=dict(bgcolor="white", font_color=TEXTO, bordercolor=REJILLA),
        showlegend=False,
        bargap=0.15,
    )
    fig.update_xaxes(title_text=eje_x, gridcolor=REJILLA, zeroline=False, linecolor=REJILLA)
    fig.update_yaxes(title_text=eje_y, gridcolor=REJILLA, zeroline=False, linecolor=REJILLA)
    return fig


def _resumen_precio(df: pd.DataFrame, por: str | pd.Series) -> pd.DataFrame:
    """Precio mediano y número de ventas por grupo."""
    return df.groupby(por, observed=True)["SalePrice"].agg(mediana="median", ventas="size").reset_index()


# --- Mercado -----------------------------------------------------------------------------------------

def price_histogram(df: pd.DataFrame) -> go.Figure:
    """Cuántas viviendas se vendieron en cada rango de precio (tramos de $20k)."""
    fig = go.Figure(go.Histogram(
        x=df["SalePrice"],
        xbins=dict(size=20_000),
        marker=dict(color=PRIMARIO, line=dict(color="white", width=1)),
        hovertemplate="Precio: %{x}<br>Viviendas: %{y:,}<extra></extra>",
    ))
    mediana = df["SalePrice"].median()
    fig.add_vline(
        x=mediana, line=dict(color=TEXTO, width=1.5, dash="dash"),
        annotation=dict(text=f"Mediana ${mediana:,.0f}", font_color=TEXTO), annotation_position="top right",
    )
    fig.update_xaxes(tickformat="$~s")
    return _estilo(fig, eje_x="Precio de venta (USD)", eje_y="Número de viviendas")


def price_by_neighborhood(df: pd.DataFrame) -> go.Figure:
    """Precio mediano por vecindario, de mayor (arriba) a menor."""
    res = _resumen_precio(df, "Neighborhood").sort_values("mediana")
    res["nombre"] = res["Neighborhood"].map(NEIGHBORHOOD_NAMES).fillna(res["Neighborhood"])
    fig = go.Figure(go.Bar(
        x=res["mediana"], y=res["nombre"], orientation="h",
        marker=dict(color=PRIMARIO, cornerradius=4),
        customdata=res["ventas"],
        hovertemplate="<b>%{y}</b><br>Precio mediano: $%{x:,.0f}<br>Ventas: %{customdata:,}<extra></extra>",
    ))
    fig.update_xaxes(tickformat="$~s")
    return _estilo(fig, alto=max(320, 24 * len(res) + 60), eje_x="Precio mediano (USD)")


# --- Características ---------------------------------------------------------------------------------

def price_by_quality(df: pd.DataFrame) -> go.Figure:
    """Rango de precios para cada nivel de calidad general (caja = 50% central de las ventas)."""
    fig = go.Figure(go.Box(
        x=df["OverallQual"], y=df["SalePrice"],
        marker=dict(color=PRIMARIO, size=5, opacity=0.6),
        line=dict(width=1.5), fillcolor="rgba(164, 140, 92, 0.25)",
        boxpoints="outliers",
        hovertemplate="Calidad %{x}<br>Precio: $%{y:,.0f}<extra></extra>",
    ))
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(tickformat="$~s")
    return _estilo(fig, eje_x="Calidad general (1 = muy mala, 10 = excelente)", eje_y="Precio de venta (USD)")


def price_vs_area(df: pd.DataFrame) -> go.Figure:
    """Cada punto es una venta: precio contra área habitable."""
    nombres = df["Neighborhood"].map(NEIGHBORHOOD_NAMES).fillna(df["Neighborhood"])
    fig = go.Figure(go.Scattergl(
        x=df["GrLivArea"], y=df["SalePrice"], mode="markers",
        marker=dict(color=PRIMARIO, size=8, opacity=0.5, line=dict(color="white", width=1)),
        customdata=list(zip(nombres, df["OverallQual"], df["YearBuilt"])),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>Precio: $%{y:,.0f}<br>Área: %{x:,} pie²"
            "<br>Calidad: %{customdata[1]} · Construida en %{customdata[2]}<extra></extra>"
        ),
    ))
    fig.update_yaxes(tickformat="$~s")
    fig.update_xaxes(tickformat=",")
    return _estilo(fig, eje_x="Área habitable (pie²)", eje_y="Precio de venta (USD)")


# --- Tendencia ---------------------------------------------------------------------------------------

def _por_mes(df: pd.DataFrame) -> pd.DataFrame:
    res = _resumen_precio(df, ["YrSold", "MoSold"])
    res["fecha"] = pd.to_datetime(dict(year=res["YrSold"], month=res["MoSold"], day=1))
    res["etiqueta"] = [f"{MESES[m - 1]} {a}" for a, m in zip(res["YrSold"], res["MoSold"])]
    return res.sort_values("fecha")


def monthly_median_price(df: pd.DataFrame) -> go.Figure:
    """Precio mediano de las ventas de cada mes."""
    res = _por_mes(df)
    fig = go.Figure(go.Scatter(
        x=res["fecha"], y=res["mediana"], mode="lines+markers",
        line=dict(color=PRIMARIO, width=2), marker=dict(size=8, color=PRIMARIO, line=dict(color="white", width=2)),
        customdata=list(zip(res["etiqueta"], res["ventas"])),
        hovertemplate="<b>%{customdata[0]}</b><br>Precio mediano: $%{y:,.0f}<br>Ventas: %{customdata[1]}<extra></extra>",
    ))
    fig.update_yaxes(tickformat="$~s")
    fig.update_xaxes(dtick="M6", tickformat="%m/%Y")
    return _estilo(fig, eje_y="Precio mediano (USD)")


def monthly_sales(df: pd.DataFrame) -> go.Figure:
    """Número de ventas de cada mes."""
    res = _por_mes(df)
    fig = go.Figure(go.Bar(
        x=res["fecha"], y=res["ventas"],
        marker=dict(color=PRIMARIO, cornerradius=4),
        customdata=res["etiqueta"],
        hovertemplate="<b>%{customdata}</b><br>Ventas: %{y}<extra></extra>",
    ))
    fig.update_xaxes(dtick="M6", tickformat="%m/%Y")
    return _estilo(fig, eje_y="Número de ventas")


# --- Variables del modelo ----------------------------------------------------------------------------

def numeric_correlations(df: pd.DataFrame, columnas: list[str]) -> go.Figure:
    """Relación (correlación de Spearman) de cada variable numérica con el precio, ordenada por fuerza."""
    # Con filtros muy estrechos una variable puede quedar constante: no tiene correlación y se omite.
    variables = [c for c in columnas if df[c].nunique() > 1] if df["SalePrice"].nunique() > 1 else []
    corr = df[variables].corrwith(df["SalePrice"], method="spearman").dropna().sort_values()
    fig = go.Figure(go.Bar(
        x=corr.values, y=[FEATURE_LABELS.get(c, c) for c in corr.index], orientation="h",
        marker=dict(color=[PRIMARIO if v >= 0 else NEGATIVO for v in corr.values], cornerradius=4),
        hovertemplate="<b>%{y}</b><br>Relación con el precio: %{x:.2f}<extra></extra>",
    ))
    fig.update_xaxes(range=[-1, 1], dtick=0.25, zeroline=True, zerolinecolor=TEXTO_SECUNDARIO, zerolinewidth=1)
    return _estilo(fig, alto=max(320, 24 * len(corr) + 60), eje_x="Relación con el precio (−1 a 1)")


def price_by_category(df: pd.DataFrame, columna: str) -> go.Figure:
    """Precio mediano por cada valor de una variable categórica."""
    etiquetas = CATEGORY_LABELS.get(columna, {})
    valores = df[columna].map(lambda v: MISSING_LABEL if pd.isna(v) else etiquetas.get(v, v))
    res = _resumen_precio(df, valores.rename("valor"))

    if columna in QUALITY_COLUMNS:
        # Orden natural de la escala: "No tiene" abajo, "Excelente" arriba.
        orden = [MISSING_LABEL, *QUALITY_LABELS.values()]
        res = res.set_index("valor").reindex([o for o in orden if o in set(res["valor"])]).reset_index()
    else:
        res = res.sort_values("mediana")

    fig = go.Figure(go.Bar(
        x=res["mediana"], y=res["valor"], orientation="h",
        marker=dict(color=PRIMARIO, cornerradius=4),
        customdata=res["ventas"],
        hovertemplate="<b>%{y}</b><br>Precio mediano: $%{x:,.0f}<br>Ventas: %{customdata:,}<extra></extra>",
    ))
    fig.update_xaxes(tickformat="$~s")
    return _estilo(fig, alto=max(260, 28 * len(res) + 60), eje_x="Precio mediano (USD)")
