"""Predecir Varias Casas: tabla (filas = variables, columnas = casas) → POST /predict_multiple_rows → modal."""

import streamlit as st

from components.house_table import house_table, preparar
from components.prediccion_ui import aviso_api, llamar_api
from core.formato import fecha_legible
from services import api_client


@st.dialog("Precios estimados")
def mostrar_predicciones(casas: list[int], respuesta: dict) -> None:
    # La API devuelve las predicciones en el mismo orden en que se enviaron las filas; su id (uuid)
    # se reemplaza por el número de casa de la tabla.
    st.caption(f"Modelo {respuesta['model_name']} · {respuesta['model_alias']} "
               f"(versión {respuesta['model_version']})")
    for i, (casa, pred) in enumerate(zip(casas, respuesta["predictions"])):
        if i:
            st.divider()
        st.markdown(f"#### Casa {casa}")
        st.metric("Precio de venta estimado", f"${pred['prediction']:,.0f}")
        st.markdown(f":material/schedule: **Solicitado el** {fecha_legible(pred['requested_at'])}")
    if st.button("Cerrar", width="stretch"):
        st.rerun()


st.title("Predecir Varias Casas")
st.caption(
    "Cada columna es una vivienda y cada fila una de sus 31 características. "
    "Agrega casas con el botón **+** (cada casa nueva empieza como una vivienda típica), quítalas con **−** "
    "y desmarca **Predecir** si no quieres incluir alguna."
)
aviso_api()

casas = house_table()
preparadas = preparar(casas)

for casa, _, errores in preparadas:
    for error in errores:
        st.warning(f"Casa {casa}: {error}", icon=":material/warning:")

n = len(preparadas)
hay_errores = any(errores for _, _, errores in preparadas)
if n == 0:
    st.info("Marca al menos una casa en la fila **Predecir**.", icon=":material/check_box:")

# Botón verde abajo a la derecha: estilos.css pinta los botones cuya key empieza con "predecir"
st.divider()
_, derecha = st.columns([3, 1])
etiqueta = f"Predecir {n} casa" if n == 1 else f"Predecir {n} casas"
if derecha.button(etiqueta, key="predecir_varias", type="primary", icon=":material/calculate:",
                  disabled=n == 0 or hay_errores, width="stretch"):
    filas = [fila for _, fila, _ in preparadas]
    respuesta = llamar_api(api_client.predict_multiple_rows, filas, mensaje=f"Calculando {n} precios...")
    if respuesta:
        mostrar_predicciones([casa for casa, _, _ in preparadas], respuesta)
