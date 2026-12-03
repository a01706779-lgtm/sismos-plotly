# Sismos en el mundo y en Norteamérica (1970-2019)

Actividad de visualización con **Plotly** y **Dash**.

## Integrantes

| Nombre | Matrícula |
|---|---|
| Juan Pablo Sepúlveda Rodríguez | A01706779 |
| Salvador Torres Uribe | A07045786 |

## Dataset

[Earthquakes - Kaggle](https://www.kaggle.com/datasets/danielpe/earthquakes)

Catálogo de 3.27 millones de eventos sísmicos registrados por el Servicio Geológico de Estados Unidos (USGS) entre 1970 y marzo de 2019: fecha, ubicación, profundidad, magnitud y tipo de evento (sismo, explosión de cantera, prueba nuclear, sismo de hielo, etc.).

## Contenido del repositorio

| Archivo | Descripción |
|---|---|
| `analisis_sismos.ipynb` | Análisis exploratorio, esquemas de color y las 10 gráficas con su descripción |
| `dashboard.py` | Dashboard en Dash: un menú para elegir la gráfica, que actualiza la gráfica, su título y su descripción |
| `datos/` | Tablas reducidas que genera el notebook y que usa el dashboard |
| `requirements.txt` | Librerías necesarias |

El archivo original (`consolidated_data.csv`, 640 MB) no está en el repositorio porque GitHub no acepta archivos de más de 100 MB. Para correr el notebook desde cero hay que descargarlo de Kaggle.

## Cómo correr el dashboard

```
pip install -r requirements.txt
python dashboard.py
```

Después abrir `http://127.0.0.1:8050` en el navegador.
