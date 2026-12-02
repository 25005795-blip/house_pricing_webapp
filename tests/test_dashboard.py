"""Pruebas del Dashboard: KPIs, filtros y gráficos con AppTest (sin navegador)."""

from streamlit.testing.v1 import AppTest
import pytest

from components import charts
from components.filters import KEYS
from core.labels import MODEL_CATEGORICAL_FEATURES, MODEL_NUMERIC_FEATURES
from services.data import load_train_data

PAGINA = "views/dashboard.py"


@pytest.fixture
def at():
    return AppTest.from_file(PAGINA, default_timeout=60).run()


def _ventas(at) -> int:
    return int(at.metric[0].value.replace(",", ""))


def test_dashboard_muestra_kpis(at):
    assert not at.exception
    assert [m.label for m in at.metric] == ["Número de ventas", "Precio mediano", "Precio promedio", "Precio por pie²"]
    assert _ventas(at) == 1460
    assert not at.metric[0].delta  # Sin filtros no hay comparación


def test_filtros_reducen_las_ventas(at):
    at.multiselect(key=KEYS["vecindario"]).set_value(["NAmes"]).run()
    at.slider(key=KEYS["calidad"]).set_value((7, 10)).run()
    assert not at.exception
    assert 0 < _ventas(at) < 225  # NAmes tiene 225 ventas en total
    assert at.metric[1].delta


def test_filtro_sin_resultados_muestra_aviso(at):
    at.multiselect(key=KEYS["vecindario"]).set_value(["Blueste"]).run()
    at.slider(key=KEYS["calidad"]).set_value((10, 10)).run()
    assert not at.exception
    assert len(at.warning) == 1


@pytest.mark.parametrize("columna", MODEL_CATEGORICAL_FEATURES)
def test_grafico_por_categoria(columna):
    df = load_train_data.__wrapped__()
    fig = charts.price_by_category(df, columna)
    assert len(fig.data[0].y) == df[columna].fillna("x").nunique()


def test_correlaciones_cubren_las_variables_numericas():
    df = load_train_data.__wrapped__()
    assert len(charts.numeric_correlations(df, MODEL_NUMERIC_FEATURES).data[0].x) == len(MODEL_NUMERIC_FEATURES)
