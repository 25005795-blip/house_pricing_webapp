"""Predicciones: consulta a la API de House Pricing (pendiente)."""

import streamlit as st

from core.config import settings

st.title("Predicciones")
st.info(
    f"Pendiente: esta página enviará viviendas a la API ({settings.api_url}) y mostrará el precio estimado.",
    icon=":material/construction:",
)
