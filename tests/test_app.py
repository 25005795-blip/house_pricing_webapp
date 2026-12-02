"""Pruebas de humo: cada página se ejecuta sin errores (AppTest corre la app sin navegador)."""

from streamlit.testing.v1 import AppTest
import pytest


def test_app_arranca_en_dashboard():
    at = AppTest.from_file("app.py", default_timeout=30).run()
    assert not at.exception
    assert at.title[0].value == "Dashboard"


@pytest.mark.parametrize("page, title", [("views/predicciones.py", "Predicciones"), ("views/usuario.py", "Usuario")])
def test_paginas_pendientes(page, title):
    at = AppTest.from_file(page, default_timeout=30).run()
    assert not at.exception
    assert at.title[0].value == title
