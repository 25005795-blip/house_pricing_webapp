"""Cliente de la API de House Pricing (se usará en la página de Predicciones)."""

import requests

from core.config import settings

TIMEOUT_SECONDS = 30


def health() -> bool:
    """True si la API responde en /health."""
    try:
        return requests.get(f"{settings.api_url}/health", timeout=5).ok
    except requests.RequestException:
        return False


def predict_multiple_rows(rows: list[dict]) -> dict:
    """Envía filas crudas (todas las columnas del dataset) a POST /predict_multiple_rows."""
    response = requests.post(f"{settings.api_url}/predict_multiple_rows", json=rows, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.json()
