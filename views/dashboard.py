"""Dashboard: analítica de los datos de entrenamiento para el equipo de negocio."""

import streamlit as st

from components import charts
from components.filters import sidebar_filters
from components.kpis import kpi_row
from core.labels import FEATURE_LABELS, MODEL_CATEGORICAL_FEATURES, MODEL_NUMERIC_FEATURES, NEIGHBORHOOD_NAMES
from services.data import load_train_data


def mostrar(fig) -> None:
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


st.title("Dashboard")
st.caption(
    "Ventas de viviendas en Ames, Iowa (2006–2010): los datos con los que se entrenó el modelo de precios. "
    "Usa los filtros del menú lateral para enfocarte en un segmento del mercado."
)

df = load_train_data()
filtrado = sidebar_filters(df)

if filtrado.empty:
    st.warning("Ninguna vivienda cumple los filtros seleccionados. Amplía algún rango o restablece los filtros.",
               icon=":material/filter_alt_off:")
    st.stop()

if len(filtrado) < len(df):
    st.caption(f"Mostrando **{len(filtrado):,}** de {len(df):,} viviendas. "
               "Las variaciones de los indicadores se comparan contra el total.")

kpi_row(filtrado, df)

# --- Mercado -----------------------------------------------------------------------------------------
st.header("Mercado", divider="gray")
col1, col2 = st.columns(2)
with col1:
    st.subheader("¿A qué precio se venden las viviendas?")
    st.caption("Número de viviendas vendidas en cada rango de precio. La línea punteada marca el precio mediano.")
    mostrar(charts.price_histogram(filtrado))
with col2:
    st.subheader("Precio mediano por vecindario")
    st.caption("La ubicación es uno de los factores que más cambia el precio. Pasa el cursor para ver el número de ventas.")
    mostrar(charts.price_by_neighborhood(filtrado))

# --- Características ---------------------------------------------------------------------------------
st.header("Calidad y tamaño", divider="gray")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Precio según la calidad general")
    st.caption("Cada caja agrupa la mitad central de las ventas de ese nivel; la línea interior es la mediana.")
    mostrar(charts.price_by_quality(filtrado))
with col2:
    st.subheader("Precio vs. área habitable")
    st.caption("Cada punto es una venta. Las casas más grandes tienden a venderse más caras.")
    mostrar(charts.price_vs_area(filtrado))

# --- Tendencia ---------------------------------------------------------------------------------------
st.header("Tendencia en el tiempo", divider="gray")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Precio mediano por mes")
    st.caption("Los meses con pocas ventas pueden variar mucho; revisa el número de ventas al lado.")
    mostrar(charts.monthly_median_price(filtrado))
with col2:
    st.subheader("Número de ventas por mes")
    st.caption("Permite ver la temporada alta del mercado (normalmente en verano).")
    mostrar(charts.monthly_sales(filtrado))

# --- Variables del modelo ----------------------------------------------------------------------------
st.header("Variables que usa el modelo", divider="gray")
st.caption(
    f"El modelo de precios usa {len(MODEL_NUMERIC_FEATURES) + len(MODEL_CATEGORICAL_FEATURES)} variables. "
    "Aquí se ve cómo se relaciona cada una con el precio de venta."
)
col1, col2 = st.columns(2)
with col1:
    st.subheader("Variables numéricas")
    st.caption("Qué tanto sube el precio cuando la variable aumenta: 1 = siempre sube, 0 = no hay relación, "
               "valores negativos (en gris) = el precio baja.")
    mostrar(charts.numeric_correlations(filtrado, MODEL_NUMERIC_FEATURES))
with col2:
    st.subheader("Variables categóricas")
    columna = st.selectbox(
        "Variable", MODEL_CATEGORICAL_FEATURES, format_func=lambda c: FEATURE_LABELS.get(c, c),
        index=MODEL_CATEGORICAL_FEATURES.index("KitchenQual"), key="dashboard_categoria",
    )
    st.caption("Precio mediano para cada valor de la variable elegida.")
    mostrar(charts.price_by_category(filtrado, columna))

# --- Datos -------------------------------------------------------------------------------------------
with st.expander("Ver los datos filtrados", icon=":material/table:"):
    columnas = ["SalePrice", *MODEL_NUMERIC_FEATURES, *MODEL_CATEGORICAL_FEATURES]
    tabla = filtrado[["Id", *columnas]].assign(Neighborhood=filtrado["Neighborhood"].map(NEIGHBORHOOD_NAMES))
    tabla = tabla.rename(columns={"SalePrice": "Precio de venta (USD)", **FEATURE_LABELS})
    st.dataframe(tabla, hide_index=True, width="stretch")
    st.download_button(
        "Descargar CSV", tabla.to_csv(index=False).encode("utf-8-sig"),
        file_name="viviendas_filtradas.csv", mime="text/csv", icon=":material/download:",
    )
