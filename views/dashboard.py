"""Dashboard: analítica de los datos de entrenamiento para el equipo de negocio."""

import streamlit as st

from services.data import load_train_data

st.title("Dashboard")
st.caption("Análisis de los datos con los que se entrenó el modelo de precios de viviendas.")

df = load_train_data()

# Resumen mínimo para confirmar que los datos cargan. Los gráficos se construyen en la siguiente etapa.
col1, col2, col3 = st.columns(3)
col1.metric("Viviendas", f"{len(df):,}")
col2.metric("Precio mediano", f"${df['SalePrice'].median():,.0f}")
col3.metric("Vecindarios", df["Neighborhood"].nunique())

st.info("En construcción: aquí irán los gráficos y filtros del análisis.", icon=":material/construction:")
