# Sismos en el mundo y en Norteamérica (1970-2019)

Actividad de visualización con **Plotly** y **Dash**.

## Integrantes

| Nombre | Matrícula |
|---|---|
| Juan Pablo Sepúlveda Rodríguez | A01706779 |
| Salvador Torres Uribe | A07045786 |

## Dataset

[Earthquakes - Kaggle](https://www.kaggle.com/datasets/danielpe/earthquakes)

Tenemos un catálogo de 3.27 millones de eventos sísmicos registrados por el Servicio Geológico de Estados Unidos que sucedieron entre 1970 y marzo de 2019: con fecha, ubicación, profundidad, magnitud y tipo de evento (ya sea sismo, explosión de cantera, prueba nuclear, sismo de hielo, u otro).

## Contenido del repositorio

| Archivo | Descripción |
|---|---|
| `analisis_sismos.ipynb` | Análisis exploratorio, esquemas de color y las 10 gráficas con su descripción |
| `dashboard.py` | Dashboard en Dash: un menú para elegir la gráfica también que actualiza la gráfica y su título y su descripción |
| `datos/` | Tablas (reducidas) que genera el notebook y que se usa en el dashboard |
| `requirements.txt` | Librerías necesarias |

El archivo original (`consolidated_data.csv`, pesa 640 MB) no está como tal en el repositorio porque GitHub no aceptaba archivos de tanto peso, entonces por si se necesita ver el notebook en Colab primero hay que descargar el csv con el link (ya está en el DASH) de Kaggle.

## Cómo correr el dashboard (para Paco, si es que lo necesita profe)

```
pip install -r requirements.txt
python dashboard.py
```

Después abrir `http://127.0.0.1:8050` en el navegador.


## Notas Importantes con respecto al Trabajo 

* Dash no abre el navegador automáticamente: hay que copiar la dirección `http://127.0.0.1:8050` que aparece en la terminal y pegarla en el navegador.
* Usamos IA como apoyo para el código (gráficas en la app.py). El análisis y las decisiones las revisamos nosotros y las redacciones también.
