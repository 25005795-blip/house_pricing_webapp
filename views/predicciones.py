"""Predecir Precio Una Casa: el usuario describe una vivienda y la API (POST /predict_one_row) estima su precio."""

import streamlit as st

from components.house_form import build_payload, house_inputs, validate
from components.prediccion_ui import aviso_api, llamar_api
from core.formato import fecha_legible
from services import api_client


@st.dialog("Precio estimado")
def mostrar_prediccion(resultado: dict) -> None:
    st.metric("Precio de venta estimado", f"${resultado['prediction']:,.0f}")
    st.markdown(f":material/schedule: **Solicitado el** {fecha_legible(resultado['requested_at'])}")
    st.caption(f"Modelo {resultado['model_name']} · {resultado['model_alias']} (versión {resultado['model_version']})")
    if st.button("Cerrar", width="stretch"):
        st.rerun()


st.title("Predecir Precio Una Casa")
st.caption("Describe una vivienda con sus 31 características y el modelo estimará su precio de venta. "
           "Los valores iniciales corresponden a una vivienda típica de los datos de entrenamiento: "
           "abre cada sección con el triángulo ▶ para ajustarlos.")
aviso_api()

valores = house_inputs()
fila = build_payload(valores)
errores = validate(fila)
for error in errores:
    st.warning(error, icon=":material/warning:")

# Botón verde: estilos.css pinta los botones cuya key empieza con "predecir"
if st.button("Predecir", key="predecir", type="primary", icon=":material/calculate:",
             disabled=bool(errores), width="stretch"):
    resultado = llamar_api(api_client.predict_one_row, fila)
    if resultado:
        mostrar_prediccion(resultado)
