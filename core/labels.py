"""Nombres en español de las variables y de sus códigos, para mostrarlos al equipo de negocio.

Fuente de los códigos: House_pricing/data/raw/data_description.txt.
"""

# Variables que usa el modelo (House_pricing/pipeline_config.yaml → MODEL_FEATURES + YrSold).
# Si el modelo cambia de variables, actualizar estas dos listas.
MODEL_NUMERIC_FEATURES = [
    "GrLivArea", "GarageArea", "TotalBsmtSF", "1stFlrSF", "YearBuilt", "YearRemodAdd", "GarageYrBlt",
    "MasVnrArea", "BsmtFinSF1", "LotFrontage", "OverallQual", "GarageCars", "FullBath", "TotRmsAbvGrd",
    "MSSubClass", "Fireplaces", "OverallCond", "HalfBath", "BedroomAbvGr", "BsmtFullBath", "YrSold",
]
MODEL_CATEGORICAL_FEATURES = [
    "Neighborhood", "ExterQual", "BsmtQual", "KitchenQual", "GarageFinish", "FireplaceQu",
    "Foundation", "GarageType", "BsmtFinType1", "HeatingQC",
]

FEATURE_LABELS = {
    "GrLivArea": "Área habitable (pie²)",
    "GarageArea": "Área del garaje (pie²)",
    "TotalBsmtSF": "Área del sótano (pie²)",
    "1stFlrSF": "Área del primer piso (pie²)",
    "YearBuilt": "Año de construcción",
    "YearRemodAdd": "Año de remodelación",
    "GarageYrBlt": "Año de construcción del garaje",
    "MasVnrArea": "Área de revestimiento de piedra/ladrillo (pie²)",
    "BsmtFinSF1": "Área terminada del sótano (pie²)",
    "LotFrontage": "Frente del lote (pies)",
    "OverallQual": "Calidad general (1–10)",
    "GarageCars": "Capacidad del garaje (autos)",
    "FullBath": "Baños completos",
    "TotRmsAbvGrd": "Habitaciones (sin sótano)",
    "MSSubClass": "Tipo de vivienda (código)",
    "Fireplaces": "Chimeneas",
    "OverallCond": "Estado general (1–10)",
    "HalfBath": "Medios baños",
    "BedroomAbvGr": "Dormitorios",
    "BsmtFullBath": "Baños completos en sótano",
    "YrSold": "Año de venta",
    "Neighborhood": "Vecindario",
    "ExterQual": "Calidad del exterior",
    "BsmtQual": "Calidad del sótano",
    "KitchenQual": "Calidad de la cocina",
    "GarageFinish": "Acabado del garaje",
    "FireplaceQu": "Calidad de la chimenea",
    "Foundation": "Tipo de cimentación",
    "GarageType": "Tipo de garaje",
    "BsmtFinType1": "Acabado del sótano",
    "HeatingQC": "Calidad de la calefacción",
}

NEIGHBORHOOD_NAMES = {
    "Blmngtn": "Bloomington Heights", "Blueste": "Bluestem", "BrDale": "Briardale",
    "BrkSide": "Brookside", "ClearCr": "Clear Creek", "CollgCr": "College Creek",
    "Crawfor": "Crawford", "Edwards": "Edwards", "Gilbert": "Gilbert",
    "IDOTRR": "Iowa DOT y ferrocarril", "MeadowV": "Meadow Village", "Mitchel": "Mitchell",
    "NAmes": "North Ames", "NoRidge": "Northridge", "NPkVill": "Northpark Villa",
    "NridgHt": "Northridge Heights", "NWAmes": "Northwest Ames", "OldTown": "Old Town",
    "SWISU": "South & West of ISU", "Sawyer": "Sawyer", "SawyerW": "Sawyer West",
    "Somerst": "Somerset", "StoneBr": "Stone Brook", "Timber": "Timberland", "Veenker": "Veenker",
}

# Escala de calidad, de peor a mejor (el orden se usa en los gráficos).
QUALITY_LABELS = {"Po": "Mala", "Fa": "Regular", "TA": "Típica", "Gd": "Buena", "Ex": "Excelente"}
QUALITY_COLUMNS = ["ExterQual", "BsmtQual", "KitchenQual", "FireplaceQu", "HeatingQC"]

CATEGORY_LABELS = {
    **{col: QUALITY_LABELS for col in QUALITY_COLUMNS},
    "Neighborhood": NEIGHBORHOOD_NAMES,
    "GarageFinish": {"Unf": "Sin terminar", "RFn": "Semi-terminado", "Fin": "Terminado"},
    "Foundation": {
        "BrkTil": "Ladrillo y teja", "CBlock": "Bloque de concreto", "PConc": "Concreto vaciado",
        "Slab": "Losa", "Stone": "Piedra", "Wood": "Madera",
    },
    "GarageType": {
        "2Types": "Más de un tipo", "Attchd": "Adosado", "Basment": "En sótano",
        "BuiltIn": "Integrado", "CarPort": "Cochera abierta", "Detchd": "Separado",
    },
    "BsmtFinType1": {
        "GLQ": "Habitable, buena calidad", "ALQ": "Habitable, promedio", "BLQ": "Habitable, bajo promedio",
        "Rec": "Área recreativa", "LwQ": "Baja calidad", "Unf": "Sin terminar",
    },
}

# Variables discretas con leyenda (código → significado), para los selectores de Predicciones.
SCALE_1_10 = {
    10: "Muy excelente", 9: "Excelente", 8: "Muy buena", 7: "Buena", 6: "Por encima del promedio",
    5: "Promedio", 4: "Por debajo del promedio", 3: "Regular", 2: "Mala", 1: "Muy mala",
}
MSSUBCLASS_LABELS = {
    20: "1 piso, 1946 o posterior", 30: "1 piso, 1945 o anterior", 40: "1 piso con ático terminado",
    45: "1½ pisos, segundo piso sin terminar", 50: "1½ pisos, terminado", 60: "2 pisos, 1946 o posterior",
    70: "2 pisos, 1945 o anterior", 75: "2½ pisos", 80: "Varios niveles (split)",
    85: "Entrada a medio nivel (split foyer)", 90: "Dúplex",
    120: "1 piso en condominio, 1946 o posterior", 150: "1½ pisos en condominio",
    160: "2 pisos en condominio, 1946 o posterior", 180: "Condominio de varios niveles",
    190: "Convertida para 2 familias",
}

# En estas columnas un vacío significa que la vivienda no tiene ese elemento (no es un dato perdido).
MISSING_LABEL = "No tiene"
