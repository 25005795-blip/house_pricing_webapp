"""Piezas comunes de las páginas de predicción: estado de la API y llamada con manejo de errores.

El botón verde "Predecir…" se pinta en assets/estilos.css: basta con que su key empiece con "predecir".
"""

from collections.abc import Callable

import requests
import streamlit as st

from core.config import settings
from services import api_client


@st.cache_data(ttl=15, show_spinner=False)
def api_disponible() -> bool:
    # Se cachea 15 s para no consultar /health cada vez que se mueve un control.
    return api_client.health()


def aviso_api() -> None:
    """Muestra un error si la API de predicción no responde."""
    if not api_disponible():
        st.error(f"No se pudo conectar con la API de predicción en {settings.api_url}. "
                 "Verifica que esté corriendo (ver House_pricing_api) y recarga la página.",
                 icon=":material/cloud_off:")


def llamar_api(funcion: Callable, *args, mensaje: str = "Calculando precio...") -> dict | None:
    """Ejecuta una función de api_client; si falla muestra el error en la página y devuelve None."""
    try:
        with st.spinner(mensaje):
            return funcion(*args)
    except requests.HTTPError as exc:
        st.error(f"La API rechazó la solicitud ({exc.response.status_code}): {exc.response.text}",
                 icon=":material/error:")
    except requests.RequestException:
        api_disponible.clear()
        st.error(f"No se pudo conectar con la API en {settings.api_url}.", icon=":material/cloud_off:")
    return None
