# CLAUDE.md

Web app en **Streamlit** para que el **equipo de negocio** (no técnico) analice los datos de
entrenamiento del modelo de precios de viviendas y, más adelante, pida predicciones a la API.
Es el tercer proyecto de la serie; los otros dos viven en carpetas hermanas dentro de `Clase/`.

- Idioma: código, docstrings, textos de la app, commits y respuestas en **español**.
- Remoto: https://github.com/25005795-blip/house_pricing_webapp.git (rama `main`).
  Creado el 2026-12-01 con la estructura inicial.

## Flujo de trabajo con git (preferencias del usuario)

- El usuario es nuevo en git. Claude hace commit + push solo cuando se le pide.
- Cada página o funcionalidad nueva va en una rama `feature/<nombre>` creada desde `main`; el
  merge a `main` se hace con un PR que el usuario revisa.
- No hay `gh` CLI: el push va por HTTPS con credenciales guardadas y los PR los abre el usuario
  desde el enlace `.../pull/new/<rama>`. Claude le entrega título y descripción listos para pegar.
- Commits con la línea `Co-Authored-By` que indique el sistema.

## Proyectos hermanos

```
Clase/
├── House_pricing/          # entrenamiento (cookiecutter data science), MLflow local
├── House_pricing_api/      # API FastAPI que sirve el modelo champion
└── House_pricing_webapp/   # esta app
```

### House_pricing (datos y modelo)
- Dataset Kaggle "House Prices" (Ames, Iowa). `data/raw/train.csv`: 1,460 filas × 81 columnas
  (`Id`, 79 variables, `SalePrice` objetivo en USD). `data/raw/test.csv` igual sin `SalePrice`.
  Diccionario de columnas y códigos: `data/raw/data_description.txt`.
- Columnas que usa el modelo (31): `pipeline_config.yaml` → `MODEL_FEATURES` + `YrSold`.
  Numéricas: GrLivArea, GarageArea, TotalBsmtSF, 1stFlrSF, YearBuilt, YearRemodAdd, GarageYrBlt,
  MasVnrArea, BsmtFinSF1, LotFrontage, OverallQual, GarageCars, FullBath, TotRmsAbvGrd, MSSubClass,
  Fireplaces, OverallCond, HalfBath, BedroomAbvGr, BsmtFullBath, YrSold. Categóricas: Neighborhood,
  ExterQual, BsmtQual, KitchenQual, GarageFinish, FireplaceQu, Foundation, GarageType,
  BsmtFinType1, HeatingQC. Buen punto de partida para el dashboard (son las que el modelo considera relevantes).
- `reports/model_results.json`: resultados de entrenamiento (`models` con Ridge, Lasso, ElasticNet,
  RandomForest, GradientBoosting, MLP; `train_target`, `y_val`, `thresholds`, `n_folds`=10).
  Útil si el dashboard muestra desempeño de modelos.
- Champion actual: v4 GradientBoosting (RMSE val ≈ 26,425). Predice `log1p(SalePrice)`; la API ya devuelve USD.

### House_pricing_api (para la página Predicciones)
- Se levanta con el conda env `env_house_pricing` (ver su CLAUDE.md); por defecto en `http://127.0.0.1:8000`.
- Endpoints: `GET /health`, `GET /model`, `POST /predict`, `POST /predict/batch`,
  `POST /predict_one_row` (una fila cruda con todas las columnas → `prediction`, `requested_at`),
  `POST /predict_multiple_rows` (arreglo de filas → `predictions: [{id, prediction, requested_at}]`).
  `/predict_multiple_rows` estaba en la rama `feature/predict-multiple-rows` de la API, pendiente de PR a `main`.
- En las filas crudas, `1stFlrSF`, `2ndFlrSF` y `3SsnPorch` van con esos nombres; NaN → `null`.
- Cliente ya preparado: `services/api_client.py` (`health()`, `predict_multiple_rows()`).

## Entorno y comandos

Se usa el **Python base de Anaconda** (3.13): ya trae streamlit 1.51, plotly 6.3, pandas 2.3,
requests y python-dotenv. No usar `env_house_pricing` aquí: no tiene streamlit (y la app no necesita mlflow).

```bash
P=/c/Users/MO/anaconda3/python.exe
$P -m streamlit run app.py      # http://localhost:8501 (runOnSave activo)
$P -m pytest -q                 # 3 pruebas de humo con streamlit.testing.AppTest
```

Ejecutar siempre desde la raíz de esta carpeta (los imports `core.`, `services.` dependen de eso).

## Arquitectura

- `app.py`: `st.set_page_config(layout="wide")` + `st.navigation(..., position="sidebar")` con
  `st.Page` por cada archivo de `views/`. Para agregar una página: crear `views/<x>.py` y añadirla a la lista.
- `views/`: una página por archivo, código a nivel de módulo (así funciona `st.Page`).
  - `dashboard.py`: **en desarrollo**. Hoy solo 3 métricas (viviendas, precio mediano, vecindarios) + aviso.
  - `predicciones.py`, `usuario.py`: placeholders (por decisión del usuario se trabajan después).
- `components/`: gráficos/widgets reutilizables (vacío).
- `services/data.py`: `load_train_data()` con `@st.cache_data`.
- `core/config.py`: `Settings` (dataclass) desde env/.env: `DATA_PATH` (default ruta absoluta a
  `../House_pricing/data/raw/train.csv`), `API_URL`. Vacías = default. Mismo patrón que la API.
- `.streamlit/config.toml`: tema claro con los colores del logo de Universidad Galileo (dorado y negro),
  sin telemetría. Primario `#8A7344` (dorado oscurecido para contraste 4.5:1 en texto/botones); los gráficos
  usan el dorado exacto del logo `#A48C5C` y gris carbón `#4A4A4A` para valores negativos (`components/charts.py`).
- `assets/`: imágenes/logos (vacío).

## Gotchas

- La carpeta de páginas se llama `views/` y **no** `pages/`: Streamlit trata `pages/` como app
  multipágina automática y choca con `st.navigation`.
- `.gitignore` excluye `*.csv` y `data/`: los datos se leen de `House_pricing`, no se copian.
- `AppTest.from_file` se ejecuta con rutas relativas a la raíz; correr pytest desde aquí.

## Siguientes pasos (Dashboard)

Audiencia de negocio: priorizar mensajes claros (KPIs, tendencias, comparaciones) sobre detalle técnico.
Ideas a validar con el usuario antes de construir:
- Filtros en el sidebar (vecindario, rango de años de construcción, calidad general).
- KPIs: precio mediano/promedio, precio por pie², número de ventas.
- Distribución de `SalePrice`; precio por vecindario; precio vs `OverallQual` y vs `GrLivArea`;
  evolución por año de venta (`YrSold`, `MoSold`); importancia/relación de las 31 features del modelo.
- Gráficos con plotly (ya instalado); poner componentes reutilizables en `components/`.
