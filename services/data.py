"""Carga de los datos de entrenamiento para el dashboard."""

import pandas as pd
import streamlit as st

from core.config import settings


@st.cache_data(show_spinner="Cargando datos...")
def load_train_data(path: str | None = None) -> pd.DataFrame:
    """Lee train.csv de House_pricing. Se cachea: el archivo se lee una sola vez por sesión del servidor."""
    return pd.read_csv(path or settings.data_path)
