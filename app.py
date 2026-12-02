"""Punto de entrada de la web app. Ejecutar con: streamlit run app.py"""

from pathlib import Path

import streamlit as st

st.set_page_config(page_title="House Pricing", page_icon=":material/home:", layout="wide")

# Estilos globales (menú lateral y secciones desplegables)
css = (Path(__file__).parent / "assets" / "estilos.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# Menú lateral agrupado por secciones: cada página vive en views/. El orden es el orden del menú.
pages = {
    "Análisis": [
        st.Page("views/dashboard.py", title="Dashboard", icon=":material/monitoring:", default=True),
    ],
    "Predicciones": [
        st.Page("views/predicciones.py", title="Predecir Precio Una Casa", icon=":material/home:"),
        st.Page("views/predecir_varias.py", title="Predecir Varias Casas", icon=":material/holiday_village:"),
    ],
    "Cuenta": [
        st.Page("views/usuario.py", title="Usuario", icon=":material/person:"),
    ],
}

st.navigation(pages, position="sidebar").run()
