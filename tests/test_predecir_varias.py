"""Pruebas de Predecir Varias Casas: tabla con casas en columnas, botones + y −, selección y modal (API falsa)."""

import json

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from components.house_form import CAMPOS, VALORES_INICIALES
from components.house_table import MAX_CASAS, clave, preparar
from services import api_client

PAGINA = "views/predecir_varias.py"


@pytest.fixture
def llamadas(monkeypatch):
    registro = []

    def falsa(filas):
        registro.append(filas)
        return {"model_name": "house_pricing_model", "model_alias": "champion", "model_version": "4",
                "predictions": [{"id": f"uuid-{i}", "prediction": 100000.0 + i,
                                 "requested_at": "2026-12-02T02:06:07Z"} for i, _ in enumerate(filas)]}

    monkeypatch.setattr(api_client, "health", lambda: True)
    monkeypatch.setattr(api_client, "predict_multiple_rows", falsa)
    st.cache_data.clear()
    return registro


@pytest.fixture
def at(llamadas):
    return AppTest.from_file(PAGINA, default_timeout=30).run()


def _titulos_casas(at) -> list[str]:
    return [m.value for m in at.markdown if m.value.startswith("**Casa ")]


def test_empieza_con_una_casa_tipica(at):
    assert not at.exception
    assert _titulos_casas(at) == ["**Casa 1**"]
    # una celda por variable (31) con el valor de la vivienda típica: menú o número según el tipo
    assert len(at.selectbox) + len(at.number_input) == len(CAMPOS) == 31
    assert at.selectbox(key=clave(1, "Neighborhood")).value == VALORES_INICIALES["Neighborhood"]
    assert at.number_input(key=clave(1, "GrLivArea")).value == VALORES_INICIALES["GrLivArea"]
    assert at.button(key="quitar_1").disabled  # no se puede quitar la única casa
    assert at.button(key="predecir_varias").label == "Predecir 1 casa"


def test_boton_mas_agrega_casas_y_menos_las_quita(at):
    at.button(key="agregar_casa").click().run()
    at.button(key="agregar_casa").click().run()
    assert _titulos_casas(at) == ["**Casa 1**", "**Casa 2**", "**Casa 3**"]
    assert at.button(key="predecir_varias").label == "Predecir 3 casas"

    # Cambio un valor de la casa 3 y quito la casa 1: la antigua casa 3 pasa a ser "Casa 2" con su valor
    at.number_input(key=clave(3, "GrLivArea")).set_value(2500).run()
    at.button(key="quitar_1").click().run()
    assert _titulos_casas(at) == ["**Casa 1**", "**Casa 2**"]
    assert at.number_input(key=clave(3, "GrLivArea")).value == 2500


def test_maximo_de_casas(at):
    for _ in range(MAX_CASAS - 1):
        at.button(key="agregar_casa").click().run()
    assert len(_titulos_casas(at)) == MAX_CASAS
    assert at.button(key="agregar_casa").disabled


def test_predice_las_casas_incluidas_y_las_numera(at, llamadas):
    at.button(key="agregar_casa").click().run()
    at.button(key="agregar_casa").click().run()
    at.checkbox(key=clave(2, "incluir")).uncheck().run()
    boton = at.button(key="predecir_varias")
    assert boton.label == "Predecir 2 casas" and not boton.disabled
    boton.click().run()
    assert not at.exception
    assert len(llamadas) == 1 and len(llamadas[0]) == 2
    json.dumps(llamadas[0])
    titulos = [m.value for m in at.markdown if m.value.startswith("#### Casa")]
    assert titulos == ["#### Casa 1", "#### Casa 3"]  # número de la tabla, no el uuid
    assert [m.value for m in at.metric] == ["$100,000", "$100,001"]
    assert len(at.divider) == 2  # 1 separador entre casas en el modal + 1 sobre el botón


def test_garaje_no_tiene_desactiva_sus_celdas(at):
    at.selectbox(key=clave(1, "GarageType")).select_index(0).run()  # opción 0 = «No tiene»
    assert at.number_input(key=clave(1, "GarageArea")).disabled
    assert at.selectbox(key=clave(1, "GarageFinish")).disabled


def test_casa_incoherente_muestra_aviso_y_desactiva(at):
    at.button(key="agregar_casa").click().run()
    at.number_input(key=clave(2, "YearRemodAdd")).set_value(1950)
    at.number_input(key=clave(2, "YearBuilt")).set_value(2000).run()
    assert [w.value.split(":")[0] for w in at.warning] == ["Casa 2"]
    assert at.button(key="predecir_varias").disabled


def test_preparar_omite_no_incluidas():
    casas = [(1, True, dict(VALORES_INICIALES)), (2, False, dict(VALORES_INICIALES))]
    assert [numero for numero, _, _ in preparar(casas)] == [1]
