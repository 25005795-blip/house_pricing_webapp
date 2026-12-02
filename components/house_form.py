"""Formulario con las 31 variables que necesita el modelo para predecir el precio de una vivienda.

Reglas de entrada (pedido del usuario):
- Dropdown (selectbox) para variables categóricas y discretas con leyenda (calidad 1–10, tipo de vivienda).
- Slider para variables continuas (áreas, años) y conteos.

Rangos y valores iniciales salen de train.csv (mín/máx y mediana; moda en categóricas). Las opciones
de cada categórica son solo las que aparecen en los datos de entrenamiento, para no enviar al modelo
una categoría que nunca vio.
"""

import streamlit as st

from core.labels import CATEGORY_LABELS, FEATURE_LABELS, MISSING_LABEL, MSSUBCLASS_LABELS, SCALE_1_10

# columna: (mínimo, máximo, paso, valor inicial)
SLIDERS = {
    "GrLivArea": (300, 5700, 10, 1460),
    "1stFlrSF": (300, 4700, 10, 1090),
    "LotFrontage": (20, 320, 1, 69),
    "MasVnrArea": (0, 1600, 10, 0),
    "TotRmsAbvGrd": (2, 14, 1, 6),
    "BedroomAbvGr": (0, 8, 1, 3),
    "FullBath": (0, 3, 1, 2),
    "HalfBath": (0, 2, 1, 0),
    "YearBuilt": (1872, 2010, 1, 1973),
    "YearRemodAdd": (1950, 2010, 1, 1994),
    "YrSold": (2006, 2010, 1, 2010),
    "TotalBsmtSF": (0, 6200, 10, 990),
    "BsmtFinSF1": (0, 5700, 10, 380),
    "BsmtFullBath": (0, 3, 1, 0),
    "GarageCars": (0, 4, 1, 2),
    "GarageArea": (0, 1420, 10, 480),
    "GarageYrBlt": (1900, 2010, 1, 1980),
    "Fireplaces": (0, 3, 1, 1),
}

# columna: (opciones en el orden del menú, valor inicial). None = la vivienda no tiene ese elemento.
DROPDOWNS = {
    "Neighborhood": (sorted(CATEGORY_LABELS["Neighborhood"], key=CATEGORY_LABELS["Neighborhood"].get), "NAmes"),
    "MSSubClass": (list(k for k in MSSUBCLASS_LABELS if k != 150), 20),  # 150 no aparece en train.csv
    "OverallQual": (list(range(10, 0, -1)), 6),
    "OverallCond": (list(range(10, 0, -1)), 5),
    "ExterQual": (["Ex", "Gd", "TA", "Fa"], "TA"),
    "KitchenQual": (["Ex", "Gd", "TA", "Fa"], "TA"),
    "HeatingQC": (["Ex", "Gd", "TA", "Fa", "Po"], "Ex"),
    "Foundation": (["PConc", "CBlock", "BrkTil", "Slab", "Stone", "Wood"], "PConc"),
    "BsmtQual": ([None, "Ex", "Gd", "TA", "Fa"], "TA"),
    "BsmtFinType1": (["GLQ", "ALQ", "BLQ", "Rec", "LwQ", "Unf"], "Unf"),
    "GarageType": ([None, "Attchd", "Detchd", "BuiltIn", "Basment", "CarPort", "2Types"], "Attchd"),
    "GarageFinish": (["Fin", "RFn", "Unf"], "Unf"),
    "FireplaceQu": (["Ex", "Gd", "TA", "Fa", "Po"], "Gd"),
}

# Si la vivienda no tiene el elemento, estos campos se desactivan y se envían como en los datos de
# entrenamiento: áreas y conteos en 0, categorías y años en null.
DEPENDIENTES = {
    "sotano": ["BsmtFinType1", "TotalBsmtSF", "BsmtFinSF1", "BsmtFullBath"],
    "garaje": ["GarageFinish", "GarageCars", "GarageArea", "GarageYrBlt"],
    "chimenea": ["FireplaceQu"],
}

SECCIONES = {
    "Ubicación y tipo": ["Neighborhood", "MSSubClass", "YrSold"],
    "Calidad y estado": ["OverallQual", "OverallCond", "ExterQual", "KitchenQual", "HeatingQC", "Foundation"],
    "Tamaño y distribución": ["GrLivArea", "1stFlrSF", "LotFrontage", "MasVnrArea",
                              "TotRmsAbvGrd", "BedroomAbvGr", "FullBath", "HalfBath"],
    "Antigüedad": ["YearBuilt", "YearRemodAdd"],
    "Sótano": ["BsmtQual", *DEPENDIENTES["sotano"]],
    "Garaje": ["GarageType", *DEPENDIENTES["garaje"]],
    "Chimeneas": ["Fireplaces", *DEPENDIENTES["chimenea"]],
}
CAMPOS = [campo for campos in SECCIONES.values() for campo in campos]  # las 31 variables, en orden de sección

# Vivienda típica de los datos de entrenamiento (valores iniciales del formulario y de cada fila nueva de la tabla)
VALORES_INICIALES = {
    **{col: inicial for col, (*_, inicial) in SLIDERS.items()},
    **{col: inicial for col, (_, inicial) in DROPDOWNS.items()},
}

AYUDAS = {
    "GrLivArea": "Área habitable sin contar el sótano.",
    "MSSubClass": "Estilo y antigüedad de la construcción.",
    "YrSold": "El modelo se entrenó con ventas de 2006 a 2010.",
    "MasVnrArea": "Área de la fachada recubierta de piedra o ladrillo. 0 si no tiene.",
    "TotRmsAbvGrd": "Habitaciones sobre el nivel del suelo, sin contar baños.",
    "YearRemodAdd": "Igual al año de construcción si nunca se remodeló.",
    "BsmtQual": "Según la altura del sótano. Elige «No tiene» si la vivienda no tiene sótano.",
    "GarageType": "Elige «No tiene» si la vivienda no tiene garaje.",
    "Fireplaces": "Con 0 chimeneas no se pide su calidad.",
}


def etiqueta_opcion(columna: str, valor) -> str:
    if valor is None:
        return MISSING_LABEL
    if columna in ("OverallQual", "OverallCond"):
        return f"{valor} – {SCALE_1_10[valor]}"
    if columna == "MSSubClass":
        return MSSUBCLASS_LABELS[valor]
    return CATEGORY_LABELS[columna].get(valor, valor)


def _widget(columna: str, desactivado: bool):
    etiqueta = FEATURE_LABELS.get(columna, columna)
    clave = f"pred_{columna}"
    if columna in DROPDOWNS:
        opciones, inicial = DROPDOWNS[columna]
        return st.selectbox(
            etiqueta, opciones, index=opciones.index(inicial), key=clave, disabled=desactivado,
            format_func=lambda v: etiqueta_opcion(columna, v), help=AYUDAS.get(columna),
        )
    minimo, maximo, paso, inicial = SLIDERS[columna]
    return st.slider(etiqueta, minimo, maximo, inicial, paso, key=clave, disabled=desactivado,
                     help=AYUDAS.get(columna))


def _desactivados() -> set[str]:
    """Campos que no aplican según lo ya elegido (se leen del estado de la sesión de la ejecución anterior)."""
    estado = st.session_state
    fuera = set()
    if estado.get("pred_BsmtQual", DROPDOWNS["BsmtQual"][1]) is None:
        fuera.update(DEPENDIENTES["sotano"])
    if estado.get("pred_GarageType", DROPDOWNS["GarageType"][1]) is None:
        fuera.update(DEPENDIENTES["garaje"])
    if estado.get("pred_Fireplaces", SLIDERS["Fireplaces"][3]) == 0:
        fuera.update(DEPENDIENTES["chimenea"])
    return fuera


def house_inputs() -> dict:
    """Dibuja el formulario (2 columnas de secciones desplegables) y devuelve los valores elegidos, sin ajustar.

    Solo la primera sección empieza abierta; las cerradas igual envían sus valores iniciales.
    """
    fuera = _desactivados()
    valores = {}
    columnas = st.columns(2)
    for i, (titulo, campos) in enumerate(SECCIONES.items()):
        # Sin icon=: con ícono propio Streamlit quita el indicador que estilos.css convierte en triángulo.
        with columnas[i % 2].expander(f"{titulo} ({len(campos)})", expanded=i == 0):
            for campo in campos:
                valores[campo] = _widget(campo, desactivado=campo in fuera)
    return valores


def build_payload(valores: dict) -> dict:
    """Fila para /predict_one_row: aplica las reglas de 'no tiene' sótano/garaje/chimenea."""
    fila = dict(valores)
    if fila["BsmtQual"] is None:
        fila.update(BsmtFinType1=None, TotalBsmtSF=0, BsmtFinSF1=0, BsmtFullBath=0)
    if fila["GarageType"] is None:
        fila.update(GarageFinish=None, GarageCars=0, GarageArea=0, GarageYrBlt=None)
    if fila["Fireplaces"] == 0:
        fila["FireplaceQu"] = None
    return fila


def validate(fila: dict) -> list[str]:
    """Incoherencias que harían la predicción poco confiable. Lista vacía = todo bien."""
    errores = []
    if fila["1stFlrSF"] > fila["GrLivArea"]:
        errores.append("El área del primer piso no puede ser mayor que el área habitable total.")
    if fila["TotRmsAbvGrd"] < fila["BedroomAbvGr"]:
        errores.append("El número de habitaciones no puede ser menor que el de dormitorios.")
    if fila["YearRemodAdd"] < fila["YearBuilt"]:
        errores.append("El año de remodelación no puede ser anterior al de construcción.")
    if fila["YrSold"] < fila["YearBuilt"]:
        errores.append("El año de venta no puede ser anterior al de construcción.")
    if fila["BsmtQual"] is not None:
        if fila["TotalBsmtSF"] == 0:
            errores.append("Si la vivienda tiene sótano, su área debe ser mayor que 0 (o elige «No tiene»).")
        elif fila["BsmtFinSF1"] > fila["TotalBsmtSF"]:
            errores.append("El área terminada del sótano no puede ser mayor que el área total del sótano.")
    if fila["GarageType"] is not None and (fila["GarageArea"] == 0 or fila["GarageCars"] == 0):
        errores.append("Si la vivienda tiene garaje, su área y capacidad deben ser mayores que 0 (o elige «No tiene»).")
    return errores
