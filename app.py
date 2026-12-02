"""Punto de entrada de la web app. Ejecutar con: streamlit run app.py"""

import streamlit as st

st.set_page_config(page_title="House Pricing", page_icon=":material/home:", layout="wide")

# Menú lateral: cada página vive en views/. El orden de la lista es el orden del menú.
pages = [
    st.Page("views/dashboard.py", title="Dashboard", icon=":material/monitoring:", default=True),
    st.Page("views/predicciones.py", title="Predicciones", icon=":material/calculate:"),
    st.Page("views/usuario.py", title="Usuario", icon=":material/person:"),
]

st.navigation(pages, position="sidebar").run()
