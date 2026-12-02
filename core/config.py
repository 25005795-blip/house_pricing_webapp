"""Configuración de la web app, leída de variables de entorno o de un archivo .env."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parents[1]
# El proyecto de entrenamiento vive al lado de esta carpeta, dentro de Clase/
DEFAULT_DATA_PATH = PROJECT_DIR.parent / "House_pricing" / "data" / "raw" / "train.csv"

load_dotenv(PROJECT_DIR / ".env")


def _env(name: str, default: str) -> str:
    # Una variable vacía en .env cuenta como no definida
    return os.getenv(name) or default


@dataclass(frozen=True)
class Settings:
    data_path: Path = Path(_env("DATA_PATH", str(DEFAULT_DATA_PATH)))
    api_url: str = _env("API_URL", "http://127.0.0.1:8000")


settings = Settings()
