"""Pruebas de Predicciones: payload de 31 variables, reglas de 'no tiene', validaciones y flujo del botón.

La API se reemplaza por funciones falsas: las pruebas no necesitan que esté corriendo.
"""

from datetime import timedelta, timezone

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from components.house_form import DROPDOWNS, SECCIONES, SLIDERS, build_payload, validate
from core.formato import fecha_legible
from core.labels import MODEL_CATEGORICAL_FEATURES, MODEL_NUMERIC_FEATURES
from services import api_client

PAGINA = "views/predicciones.py"
RESPUESTA = {"model_name": "house_pricing_model", "model_alias": "champion", "model_version": "4",
             "prediction": 162871.19, "requested_at": "2026-12-02T02:06:07.390747Z"}


@pytest.fixture
def valores():
    return {**{k: s[3] for k, s in SLIDERS.items()}, **{k: d[1] for k, d in DROPDOWNS.items()}}


def test_formulario_pide_las_31_variables_del_modelo(valores):
    campos = [c for campos in SECCIONES.values() for c in campos]
    assert len(campos) == len(set(campos)) == 31
    assert set(campos) == set(MODEL_NUMERIC_FEATURES) | set(MODEL_CATEGORICAL_FEATURES)
    assert set(build_payload(valores)) == set(campos)


def test_valores_iniciales_son_coherentes(valores):
    assert validate(build_payload(valores)) == []


def test_sin_sotano_garaje_ni_chimenea(valores):
    fila = build_payload({**valores, "BsmtQual": None, "GarageType": None, "Fireplaces": 0})
    assert fila["TotalBsmtSF"] == fila["BsmtFinSF1"] == fila["GarageArea"] == fila["GarageCars"] == 0
    assert fila["BsmtFinType1"] is fila["GarageFinish"] is fila["GarageYrBlt"] is fila["FireplaceQu"] is None
    assert validate(fila) == []


@pytest.mark.parametrize("cambios", [
    {"1stFlrSF": 3000, "GrLivArea": 1500},
    {"TotRmsAbvGrd": 2, "BedroomAbvGr": 4},
    {"YearBuilt": 2000, "YearRemodAdd": 1990},
    {"YearBuilt": 2010, "YearRemodAdd": 2010, "YrSold": 2007},
    {"TotalBsmtSF": 0},
    {"GarageArea": 0},
])
def test_validaciones(valores, cambios):
    assert len(validate(build_payload({**valores, **cambios}))) == 1


def test_fecha_legible():
    guatemala = timezone(timedelta(hours=-6))
    assert fecha_legible("2026-12-02T02:06:07.390747Z", guatemala) == "1 de diciembre de 2026, 20:06:07"


@pytest.fixture
def api_falsa(monkeypatch):
    llamadas = []
    monkeypatch.setattr(api_client, "health", lambda: True)
    monkeypatch.setattr(api_client, "predict_one_row", lambda fila: llamadas.append(fila) or RESPUESTA)
    st.cache_data.clear()  # api_disponible() se cachea entre ejecuciones
    return llamadas


def test_boton_predecir_llama_a_la_api(api_falsa):
    at = AppTest.from_file(PAGINA, default_timeout=30).run()
    assert not at.exception and not at.error
    boton = at.button(key="predecir")
    assert boton.label == "Predecir" and not boton.disabled
    boton.click().run()
    assert not at.exception
    assert len(api_falsa) == 1 and len(api_falsa[0]) == 31
    assert "$162,871" in [m.value for m in at.metric]


def test_boton_desactivado_si_hay_incoherencias(api_falsa):
    at = AppTest.from_file(PAGINA, default_timeout=30).run()
    at.selectbox(key="pred_GarageType").set_value("Attchd")
    at.slider(key="pred_GarageArea").set_value(0).run()
    assert len(at.warning) == 1
    assert at.button(key="predecir").disabled


def test_garaje_no_tiene_desactiva_sus_campos(api_falsa):
    at = AppTest.from_file(PAGINA, default_timeout=30).run()
    # Opción 0 = «No tiene» (None). En AppTest, set_value(None) vacía el selector en vez de elegirla.
    at.selectbox(key="pred_GarageType").select_index(0).run()
    assert at.slider(key="pred_GarageArea").disabled
    assert at.selectbox(key="pred_GarageFinish").disabled
    assert not at.slider(key="pred_GrLivArea").disabled


def test_secciones_desplegables(api_falsa):
    at = AppTest.from_file(PAGINA, default_timeout=30).run()
    assert at.title[0].value == "Predecir Precio Una Casa"
    assert len(at.expander) == len(SECCIONES) == 7


def test_api_caida_muestra_error(monkeypatch):
    monkeypatch.setattr(api_client, "health", lambda: False)
    st.cache_data.clear()
    at = AppTest.from_file(PAGINA, default_timeout=30).run()
    assert not at.exception
    assert len(at.error) == 1
