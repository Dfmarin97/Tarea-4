# ⚡ Centrales eléctricas del mundo: tamaño, combustible y evolución

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)][(URL_DE_STREAMLIT)](https://tarea-4-f48alrzi6eetpjzn6xuchk.streamlit.app/)

## Descripción

Este proyecto es un dashboard interactivo construido con Streamlit que comunica, a una audiencia no técnica, los resultados del análisis exploratorio de datos (EDA) de la Tarea 3 del curso *Programación para el análisis de datos* (UNAD).

El análisis usa el **Global Power Plant Database** del World Resources Institute (versión de Kaggle), con 28.664 centrales eléctricas de 164 países. Para cada central incluye su capacidad instalada (MW), combustible principal, año de puesta en operación y ubicación. Se eligió porque la transición energética es uno de los temas más importantes del siglo y permite preguntarse qué tan grandes son las centrales según su combustible y cómo ha evolucionado la capacidad instalada.

El dashboard no es un análisis nuevo: son los mismos datos y conclusiones de la Tarea 3, presentados con filtros interactivos (combustible, tamaño y año), métricas, gráficos, una validación estadística explicada en lenguaje claro y una narrativa de hallazgos.

## Captura de pantalla

![Dashboard](captura_dashboard.png)

## Dashboard publicado

👉 *[*URL_DE_STREAMLIT](https://tarea-4-f48alrzi6eetpjzn6xuchk.streamlit.app/)**

## Hallazgos principales

- Hay muchas centrales pequeñas y pocas gigantes: la mediana es de unos 19 MW, pero el promedio es de 186 MW.
- Hidroeléctrica, solar y eólica son las más numerosas; carbón (856 MW de media) y gas (384 MW) tienen las centrales más grandes.
- La diferencia de tamaño entre carbón y gas es estadísticamente significativa (prueba t de Welch, t = 22,75, p ≈ 0) y se mantiene con transformación logarítmica.
- Carbón, gas e hidroeléctrica concentran el 76,6 % de la capacidad instalada.
- La capacidad acumulada crece con fuerza desde 2000; solar y eólica arrancan tarde pero crecen rápido. Limitación: solo ~52 % de las centrales informa su año de operación y los datos llegan a ~2018.

## Instalación y ejecución local

1. Clona el repositorio:
   ```bash
   git clone https://github.com/USUARIO/REPOSITORIO.git
   cd REPOSITORIO
   ```
2. (Opcional) Crea un entorno virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate      # En Windows: venv\Scripts\activate
   ```
3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecuta la aplicación:
   ```bash
   streamlit run app.py
   ```
5. Abre http://localhost:8501 en tu navegador.

## Estructura del repositorio

| Archivo | Contenido |
|---|---|
| `app.py` | Código del dashboard |
| `global_power_plant_database.csv` | Dataset (≈7,6 MB) |
| `requirements.txt` | Dependencias |
| `README.md` | Este documento |

## Autor

**Diego Marin** · Programación para el análisis de datos (203008069) · Universidad Nacional Abierta y a Distancia (UNAD) · Diciembre de 2026

## Fuente de los datos

Global Energy Observatory, Google, KTH Royal Institute of Technology, Enipedia & World Resources Institute (2018). *Global Power Plant Database*. https://datasets.wri.org/dataset/globalpowerplantdatabase
