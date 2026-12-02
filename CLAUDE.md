# CLAUDE.md

Web app **Streamlit** para el **equipo de negocio** (no técnico): analiza los datos de entrenamiento del
modelo de precios de viviendas (Ames, Iowa) y pide predicciones a la API. Tercer proyecto de la serie en `Clase/`.

- Todo en **español**: código, textos de la app, commits y respuestas.
- Remoto: https://github.com/25005795-blip/house_pricing_webapp.git (rama `main`).

## Estado (al 2026-12-01)

- `main`: estructura inicial + Dashboard (merge directo por pedido del usuario, commit `c725f70`).
- `feature/predicciones` (push hecho, **PR a `main` pendiente** de que el usuario lo abra y revise):
  tema Galileo, menú por secciones, Predecir Precio Una Casa y Predecir Varias Casas.
- Pendiente: página Usuario (por definir con el usuario). Idea posible: cargar casas desde un CSV.

## Git (preferencias del usuario)

- Usuario nuevo en git. Commit + push **solo cuando lo pide**. Cada funcionalidad en `feature/<nombre>` desde `main`.
- Sin `gh` CLI: push por HTTPS; el usuario abre el PR en `.../pull/new/<rama>` y Claude le da título y descripción.
- Commits con la línea `Co-Authored-By` que indique el sistema.

## Proyectos hermanos

- `../House_pricing`: datos (`data/raw/train.csv` 1,460×81, `SalePrice` en USD; códigos en
  `data/raw/data_description.txt`) y modelo. Champion v4 GradientBoosting (RMSE val ≈ 26,425).
  El modelo usa **31 variables** = `MODEL_FEATURES` de `pipeline_config.yaml` (30) + `YrSold`;
  copiadas a mano en `core/labels.py` (actualizar si cambia el modelo).
- `../House_pricing_api` (FastAPI): **corre en `http://127.0.0.1:8000`** (default de `API_URL`). Se levanta con el
  conda env `env_house_pricing` (ver su CLAUDE.md). Endpoints usados: `GET /health`, `POST /predict_one_row`
  (→ `prediction`, `requested_at` UTC, `model_*`), `POST /predict_multiple_rows` (→ `predictions: [{id uuid,
  prediction, requested_at}]` en el orden enviado). Opcionales con `null`: GarageYrBlt, MasVnrArea, LotFrontage,
  BsmtQual, GarageFinish, FireplaceQu, GarageType, BsmtFinType1 (= "no tiene").

## Comandos

Python base de Anaconda (3.13: streamlit 1.51, plotly 6.3, pandas 2.3). **No** usar `env_house_pricing` aquí.
Ejecutar desde la raíz de esta carpeta.

```bash
P=/c/Users/MO/anaconda3/python.exe
$P -m streamlit run app.py      # http://localhost:8501 (runOnSave activo)
$P -m pytest -q                 # 38 pruebas (AppTest); las de predicción usan una API falsa
```

## Arquitectura

- `app.py`: carga `assets/estilos.css` + `st.navigation` con secciones Análisis (Dashboard) / Predicciones
  (Predecir Precio Una Casa → `views/predicciones.py`, Predecir Varias Casas → `views/predecir_varias.py`) /
  Cuenta (Usuario, placeholder). Página nueva: `views/<x>.py` + agregarla aquí.
- **Dashboard** (`views/dashboard.py`): filtros en sidebar (`components/filters.py`), 4 KPIs (`kpis.py`),
  gráficos plotly (`charts.py`), tabla filtrada con descarga CSV.
- **Una casa**: formulario de 31 variables en 7 `st.expander` (`components/house_form.py`: rangos, opciones,
  `VALORES_INICIALES` = casa típica, `build_payload()` aplica "no tiene" sótano/garaje/chimenea, `validate()`
  coherencia) → botón verde "Predecir" → modal `st.dialog` con precio y fecha legible (`core/formato.py`).
- **Varias casas** (`components/house_table.py`): filas = variables, columnas = casas. "Casa N" con botón −,
  botón + junto a la última (máx. 8), fila "Predecir" con casillas → botón verde "Predecir n casas" abajo a la
  derecha → modal con "Casa N" (posición en la tabla, no el uuid), precio y fecha, separados por `st.divider`.
- `components/prediccion_ui.py`: `api_disponible()` (cache 15 s), `aviso_api()`, `llamar_api()` (errores).
- `core/labels.py`: nombres en español de variables y códigos. `core/config.py`: `DATA_PATH`, `API_URL` desde .env.
- Tema (`.streamlit/config.toml`): colores del logo Universidad Galileo. Primario `#8A7344` (dorado oscurecido
  para contraste 4.5:1), gráficos `#A48C5C` (dorado del logo), negativos `#4A4A4A`, texto `#191919`.

## Reglas y decisiones del usuario

- Inputs: **dropdown** para categóricas y discretas con leyenda; **slider** para continuas y conteos (en la
  tabla de varias casas, `number_input` con mín/máx). `YrSold` se pide como variable 31.
- Secciones desplegables con triángulo ▶/▼; botón "Predecir" verde; resultados en modal con fecha legible.

## Gotchas

- Páginas en `views/`, **no** `pages/` (Streamlit lo trata como multipágina automática y choca con `st.navigation`).
- `.gitignore` excluye `*.csv` y `data/`: los datos se leen de `House_pricing`.
- `estilos.css` usa `data-testid` de Streamlit 1.51 (`stSidebarNavLink` + `aria-current="page"`, `stExpander`).
  Los `st.expander` **sin** `icon=` (si no, el CSS vuelve triángulo ese ícono). Botones verdes: toda key que
  empiece con `predecir` (`[class*="st-key-predecir"]`).
- Varias casas **no** usa `st.data_editor`: tipa por columna y cada casa mezcla números y categorías. Ids estables
  en `casas_ids` (keys `casa<id>_<variable>`); se muestran numeradas por posición.
- `AppTest`: `selectbox.set_value(None)` vacía el selector; para «No tiene» usar `select_index(0)`.
- `MSSubClass` 150 no aparece en train.csv: excluido del dropdown.
