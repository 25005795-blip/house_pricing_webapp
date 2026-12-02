# House Pricing Web App

Aplicación Streamlit para que el equipo de negocio analice los datos de entrenamiento del
modelo de precios de viviendas y consulte predicciones a través de la API.

## Páginas

| Página | Estado | Contenido |
|---|---|---|
| Dashboard | En construcción | Analítica de los datos de entrenamiento |
| Predicciones | Pendiente | Precios estimados con la API de House Pricing |
| Usuario | Pendiente | Información general del usuario |

## Requisitos

Esta carpeta debe estar junto a `House_pricing` (de ahí se leen los datos) y, para la página de
Predicciones, la API de `House_pricing_api` debe estar levantada.

```
Clase/
├── House_pricing/          # entrenamiento del modelo y datos (data/raw/train.csv)
├── House_pricing_api/      # API FastAPI
└── House_pricing_webapp/   # esta app
```

## Cómo ejecutarla

```powershell
& "C:\Users\MO\anaconda3\python.exe" -m streamlit run app.py   # http://localhost:8501
& "C:\Users\MO\anaconda3\python.exe" -m pytest -q
```

Para otro entorno: `pip install -r requirements.txt`. La configuración se toma de `.env`
(ver `.env.example`).

## Estructura

```
app.py              # entrada: configuración de la página y menú lateral
views/              # una página por archivo (dashboard, predicciones, usuario)
components/         # gráficos y widgets reutilizables
services/           # carga de datos y cliente de la API
core/config.py      # configuración (rutas, URL de la API)
assets/             # imágenes y logos
tests/              # pruebas de humo con streamlit.testing
.streamlit/         # tema y opciones del servidor
```
