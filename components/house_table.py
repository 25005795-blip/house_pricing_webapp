"""Tabla de viviendas para "Predecir Varias Casas": cada fila es una variable y cada columna una casa.

Se arma con widgets en una cuadrícula (st.columns por fila) y no con st.data_editor: data_editor define el tipo
por columna, y aquí cada columna (una casa) mezcla números y categorías.

- Celdas: menú desplegable para categóricas y discretas con leyenda; número con mín/máx para continuas y conteos.
- Encabezado: "Casa N" con botón − para quitarla y botón + al lado de la última para agregar otra.
- Fila "Predecir": casilla para incluir o no cada casa.
Usa las mismas variables, rangos, opciones y reglas que el formulario de una casa (house_form.py).
"""

import streamlit as st

from components.house_form import (
    AYUDAS, DEPENDIENTES, DROPDOWNS, SECCIONES, SLIDERS, build_payload, etiqueta_opcion, validate,
)
from core.labels import FEATURE_LABELS

MAX_CASAS = 8  # más columnas dejan las celdas demasiado angostas
CLAVE_IDS, CLAVE_SIGUIENTE = "casas_ids", "casas_siguiente"


# --- Estado: ids internos estables, para que al quitar una casa las demás conserven sus valores ---------

def _iniciar() -> None:
    if CLAVE_IDS not in st.session_state:
        st.session_state[CLAVE_IDS] = [1]
        st.session_state[CLAVE_SIGUIENTE] = 2


def _agregar() -> None:
    st.session_state[CLAVE_IDS].append(st.session_state[CLAVE_SIGUIENTE])
    st.session_state[CLAVE_SIGUIENTE] += 1


def _quitar(id_casa: int) -> None:
    st.session_state[CLAVE_IDS].remove(id_casa)


def clave(id_casa: int, campo: str) -> str:
    return f"casa{id_casa}_{campo}"


# --- Celdas ---------------------------------------------------------------------------------------------

def _no_aplica(campo: str, valores: dict) -> bool:
    """True si la casa no tiene el elemento del que depende el campo (sótano, garaje o chimenea)."""
    return (
        (campo in DEPENDIENTES["sotano"] and valores.get("BsmtQual", "") is None)
        or (campo in DEPENDIENTES["garaje"] and valores.get("GarageType", "") is None)
        or (campo in DEPENDIENTES["chimenea"] and valores.get("Fireplaces") == 0)
    )


def _celda(id_casa: int, numero: int, campo: str, desactivado: bool):
    etiqueta = f"{FEATURE_LABELS.get(campo, campo)} – Casa {numero}"  # oculta; sirve para accesibilidad
    if campo in DROPDOWNS:
        opciones, inicial = DROPDOWNS[campo]
        return st.selectbox(
            etiqueta, opciones, index=opciones.index(inicial), key=clave(id_casa, campo),
            format_func=lambda v: etiqueta_opcion(campo, v), disabled=desactivado, label_visibility="collapsed",
        )
    minimo, maximo, paso, inicial = SLIDERS[campo]
    return st.number_input(
        etiqueta, minimo, maximo, inicial, paso, key=clave(id_casa, campo),
        disabled=desactivado, label_visibility="collapsed",
    )


# --- Tabla ----------------------------------------------------------------------------------------------

def house_table() -> list[tuple[int, bool, dict]]:
    """Dibuja la tabla y devuelve, por casa y en orden: (número de casa 1..n, incluir, valores de las 31 variables)."""
    _iniciar()
    ids = list(st.session_state[CLAVE_IDS])
    n = len(ids)
    anchos = [2.2, *[1.6] * n, 0.5]  # variable | casas… | botón +

    # Encabezado: "Casa N" + botón −, y botón + al lado de la última casa
    fila = st.columns(anchos, vertical_alignment="center")
    fila[0].markdown("**Variable**")
    for numero, (col, id_casa) in enumerate(zip(fila[1:-1], ids), start=1):
        titulo, boton = col.columns([3, 1], vertical_alignment="center")
        titulo.markdown(f"**Casa {numero}**")
        boton.button("−", key=f"quitar_{id_casa}", on_click=_quitar, args=(id_casa,), disabled=n == 1,
                     help=f"Quitar la casa {numero}" if n > 1 else "Debe quedar al menos una casa")
    fila[-1].button("+", key="agregar_casa", on_click=_agregar, disabled=n >= MAX_CASAS,
                    help="Agregar una casa (empieza como una vivienda típica)" if n < MAX_CASAS
                    else f"Máximo {MAX_CASAS} casas")

    # Fila para elegir qué casas se predicen
    fila = st.columns(anchos, vertical_alignment="center")
    fila[0].markdown("**Predecir**", help="Desmarca una casa para no incluirla sin quitarla de la tabla.")
    incluir = {
        id_casa: col.checkbox(f"Predecir casa {numero}", value=True, key=clave(id_casa, "incluir"),
                              label_visibility="collapsed")
        for numero, (col, id_casa) in enumerate(zip(fila[1:-1], ids), start=1)
    }

    # Una fila por variable, agrupadas por sección
    valores = {id_casa: {} for id_casa in ids}
    for seccion, campos in SECCIONES.items():
        st.markdown(f"**:primary[{seccion}]**")
        for campo in campos:
            fila = st.columns(anchos, vertical_alignment="center")
            fila[0].markdown(FEATURE_LABELS.get(campo, campo), help=AYUDAS.get(campo))
            for numero, (col, id_casa) in enumerate(zip(fila[1:-1], ids), start=1):
                with col:
                    valores[id_casa][campo] = _celda(
                        id_casa, numero, campo, desactivado=_no_aplica(campo, valores[id_casa]))

    return [(numero, incluir[id_casa], valores[id_casa]) for numero, id_casa in enumerate(ids, start=1)]


def preparar(casas: list[tuple[int, bool, dict]]) -> list[tuple[int, dict, list[str]]]:
    """Para cada casa incluida: (número de casa, fila para la API, errores de coherencia)."""
    resultado = []
    for numero, incluida, valores in casas:
        if incluida:
            fila = build_payload(valores)
            resultado.append((numero, fila, validate(fila)))
    return resultado
