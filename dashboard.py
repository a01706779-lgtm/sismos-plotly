"""Dashboard de sismos (USGS, 1970-2019) con Dash y Plotly.

Para correrlo:
    pip install -r requirements.txt
    python dashboard.py
y abrir http://127.0.0.1:8050 en el navegador.
"""
from dash import Dash, dcc, html, Input, Output
import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Colores base: inspirados en la tierra y la lava (naranja) contra el agua y la calma (azul)
NARANJA = '#E8590C'
AZUL = '#1C6DD0'
VERDE = '#2B9348'
MORADO = '#7B2CBF'
ROJO = '#BE123C'
AMBAR = '#CA8A04'
GRIS = '#ADB5BD'
GRIS_CLARO = '#E9ECEF'
TEXTO = '#343A40'

# Esquemas de color
MONOCROMATICO = ['#FFE8D6', '#FFC9A3', '#FD9A5E', NARANJA, '#B23F05', '#7A2A02']
SECUENCIAL = ['#FDD49E', '#FC8D59', '#D7301F', '#7F0000']
COMPLEMENTARIO = [AZUL, NARANJA]
TRIADICO = [NARANJA, VERDE, MORADO]
ANALOGO = [NARANJA, ROJO, AMBAR]
COMPLEMENTARIO_DIVIDIDO = [AZUL, ROJO, AMBAR]
DIVERGENTE = [AZUL, GRIS_CLARO, NARANJA]

PLANTILLA = dict(template='plotly_white', font=dict(family='Arial', size=13, color=TEXTO),
                 title_x=0.01, title_font_size=18, margin=dict(t=90, l=60, r=30, b=60))

CARPETA = 'datos'
mundo = pd.read_csv(os.path.join(CARPETA, 'mundo_m45.csv'), parse_dates=['Fecha'])
anual = pd.read_csv(os.path.join(CARPETA, 'oklahoma_california.csv'))
tipos = pd.read_csv(os.path.join(CARPETA, 'otros_eventos.csv'))
horas = pd.read_csv(os.path.join(CARPETA, 'hora_local.csv'))
profundidad = pd.read_csv(os.path.join(CARPETA, 'profundidad_estados.csv'))
nucleares = pd.read_csv(os.path.join(CARPETA, 'nucleares.csv'), parse_dates=['Fecha'])


# ----------------------------------------------------------------------------- gráficas
def grafica_1():
    fuertes = mundo[mundo['mag'] >= 6].sort_values('mag')

    fig = px.scatter_geo(
        fuertes, lat='latitude', lon='longitude', color='depth', size='mag', size_max=14,
        color_continuous_scale=SECUENCIAL, range_color=[0, 300],
        hover_name='place',
        hover_data={'Fecha': '|%d/%m/%Y', 'mag': ':.1f', 'depth': ':.0f', 'latitude': False, 'longitude': False},
        labels={'depth': 'Profundidad (km)', 'mag': 'Magnitud', 'Fecha': 'Fecha'},
        projection='natural earth'
    )
    fig.update_traces(marker=dict(line=dict(width=0.3, color='white'), opacity=0.8))

    # Anotaciones: los dos sismos más grandes del registro
    for nombre, lat, lon in [('Sumatra 2004 · M9.1', 3.3, 95.9), ('Japón 2011 · M9.1', 38.3, 142.4)]:
        fig.add_trace(go.Scattergeo(lat=[lat], lon=[lon], mode='markers+text', text=[nombre],
                                    textposition='top center', textfont=dict(size=12, color=TEXTO),
                                    marker=dict(size=16, color='rgba(0,0,0,0)', line=dict(width=2, color=TEXTO)),
                                    showlegend=False, hoverinfo='skip'))

    fig.update_geos(showcountries=True, countrycolor='#CED4DA', showland=True, landcolor='#F8F9FA',
                    showocean=True, oceancolor='#EAF2FB', coastlinecolor='#ADB5BD')
    fig.update_layout(**PLANTILLA, height=560,
                      title='Los sismos fuertes dibujan el Cinturón de Fuego del Pacífico<br>'
                            '<sup>Sismos de magnitud 6 o más, 1970-2019 · color = profundidad</sup>',
                      coloraxis_colorbar=dict(title='Profundidad<br>(km)'))
    return fig


def grafica_2():
    fig = px.histogram(mundo, x='mag', nbins=50, log_y=True, color_discrete_sequence=[NARANJA],
                       labels={'mag': 'Magnitud', 'count': 'Número de sismos'})
    fig.update_traces(marker_line_color='white', marker_line_width=0.5,
                      hovertemplate='Magnitud %{x}<br>Sismos: %{y:,}<extra></extra>')

    conteos = {5: (mundo['mag'].between(5, 5.99)).sum(), 6: (mundo['mag'].between(6, 6.99)).sum(),
               7: (mundo['mag'].between(7, 7.99)).sum()}
    for m, n in conteos.items():
        fig.add_annotation(x=m + 0.5, y=np.log10(n / 6), text=f'M{m}: {n:,} sismos', showarrow=True,
                           arrowhead=2, ax=40, ay=-40, font=dict(color=TEXTO))

    fig.update_layout(**PLANTILLA, height=480, bargap=0.02,
                      yaxis_title='Número de sismos (escala logarítmica)',
                      title='Por cada punto de magnitud hay unas 10 veces menos sismos<br>'
                            '<sup>Sismos de magnitud 4.5 o más en el mundo, 1970-2019</sup>')
    return fig


def grafica_3():
    ESPAÑOL = {'Japan': 'Japón', 'Papua New Guinea': 'Papúa Nueva Guinea', 'Philippines': 'Filipinas',
               'Kuril Islands': 'Islas Kuriles', 'Solomon Islands': 'Islas Salomón', 'Kermadec Islands': 'Islas Kermadec',
               'Mid-Atlantic Ridge': 'Dorsal Mesoatlántica', 'Sandwich Islands': 'Islas Sandwich del Sur',
               'Russia': 'Rusia', 'Peru': 'Perú', 'Mexico': 'México', 'New Zealand': 'Nueva Zelanda'}
    top = (mundo[mundo['mag'] >= 5]['Región'].replace(ESPAÑOL).value_counts().head(15)
           .rename_axis('Región').reset_index(name='Sismos').sort_values('Sismos'))

    fig = px.bar(top, x='Sismos', y='Región', orientation='h', text='Sismos', color='Sismos',
                 color_continuous_scale=MONOCROMATICO[1:])
    fig.update_traces(texttemplate='%{text:,}', textposition='outside', cliponaxis=False,
                      hovertemplate='<b>%{y}</b><br>Sismos M5+: %{x:,}<extra></extra>')
    fig.update_layout(**PLANTILLA, height=560, coloraxis_showscale=False, xaxis_title='Sismos de magnitud 5 o más',
                      yaxis_title=None,
                      title='Indonesia y Japón concentran la mayor cantidad de sismos fuertes<br>'
                            '<sup>Las 15 regiones con más sismos de magnitud 5 o más, 1970-2019</sup>')
    return fig


def grafica_4():
    por_año = (mundo[(mundo['mag'] >= 6) & (mundo['Año'] <= 2018)]
               .groupby('Año').size().reset_index(name='Sismos'))
    promedio = por_año['Sismos'].mean()
    por_año['Diferencia'] = por_año['Sismos'] - promedio

    fig = px.bar(por_año, x='Año', y='Sismos', color='Diferencia', color_continuous_scale=DIVERGENTE,
                 color_continuous_midpoint=0)
    fig.update_traces(hovertemplate='<b>%{x}</b><br>Sismos M6+: %{y}<br>Diferencia vs promedio: %{marker.color:+.0f}<extra></extra>')
    fig.add_hline(y=promedio, line_dash='dash', line_color=TEXTO,
                  annotation_text=f'Promedio: {promedio:.0f} por año', annotation_position='top left')
    for año, texto in [(2004, 'Sumatra M9.1'), (2011, 'Japón M9.1 y réplicas')]:
        n = por_año.loc[por_año['Año'] == año, 'Sismos'].iloc[0]
        fig.add_annotation(x=año, y=n, text=texto, showarrow=True, arrowhead=2, ay=-45, font=dict(color=TEXTO))

    fig.update_layout(**PLANTILLA, height=480, yaxis_title='Sismos de magnitud 6 o más', xaxis_title='Año',
                      coloraxis_colorbar=dict(title='Vs. promedio'),
                      title='Cada año hay unos 137 sismos de magnitud 6 o más, sin una tendencia de aumento<br>'
                            '<sup>Sismos fuertes en el mundo por año, 1970-2018</sup>')
    return fig


def grafica_5():
    mayores = mundo[mundo['mag'] >= 7].copy()
    mayores['Tipo'] = pd.cut(mayores['depth'], bins=[-10, 70, 300, 800],
                             labels=['Superficial (< 70 km)', 'Intermedio (70-300 km)', 'Profundo (> 300 km)'])

    fig = px.scatter(mayores, x='depth', y='mag', color='Tipo', symbol='Tipo',
                     color_discrete_sequence=TRIADICO, marginal_x='rug', marginal_y='rug',
                     hover_name='place', hover_data={'Fecha': '|%d/%m/%Y', 'Tipo': False},
                     labels={'depth': 'Profundidad (km)', 'mag': 'Magnitud', 'Tipo': 'Tipo de sismo'})
    fig.update_traces(marker=dict(size=8, opacity=0.75, line=dict(width=0.5, color='white')), selector=dict(mode='markers'))
    fig.add_annotation(x=30, y=9.1, text='Los M9.1 fueron superficiales (~30 km)', showarrow=True,
                       arrowhead=2, ax=120, ay=10, font=dict(color=TEXTO), xref='x', yref='y')
    fig.update_layout(**PLANTILLA, height=560, legend=dict(orientation='h', y=-0.15),
                      title='Los sismos más grandes son superficiales<br>'
                            '<sup>Sismos de magnitud 7 o más, 1970-2019 · las marcas en los bordes son rugs</sup>')
    return fig


def grafica_6():
    fig = px.line(anual, x='Año', y='Sismos', color='Región', markers=True,
                  color_discrete_map={'California': AZUL, 'Oklahoma': NARANJA},
                  labels={'Sismos': 'Sismos de magnitud 3 o más', 'Región': 'Estado'})
    fig.update_traces(hovertemplate='%{x}: %{y} sismos<extra></extra>')
    fig.add_vline(x=2009, line_dash='dot', line_color=GRIS)
    fig.add_annotation(x=2009, y=1450, text='2009: empieza el<br>aumento en Oklahoma', showarrow=False,
                       xanchor='right', font=dict(color=TEXTO))
    fig.add_annotation(x=2015, y=841, text='2015: 841 sismos,<br>5 veces más que California', showarrow=True,
                       arrowhead=2, ax=20, ay=-70, font=dict(color=NARANJA))
    fig.add_annotation(x=1992, y=2045, text='1992: réplicas del sismo<br>de Landers (M7.3)', showarrow=True,
                       arrowhead=2, ax=90, ay=10, font=dict(color=AZUL))
    fig.update_layout(**PLANTILLA, height=480, xaxis_title='Año', legend_title='Estado',
                      title='Oklahoma pasó de casi no temblar a superar a California<br>'
                            '<sup>Sismos de magnitud 3 o más por año, 1970-2018</sup>')
    return fig


def grafica_7():
    fig = px.treemap(tipos, path=[px.Constant('Eventos que no son sismos'), 'Origen', 'Tipo'], values='Eventos',
                     color='Origen', color_discrete_map={'(?)': GRIS_CLARO, 'Humano': NARANJA,
                                                        'Natural': ROJO, 'Otro / sin clasificar': AMBAR})
    fig.update_traces(texttemplate='<b>%{label}</b><br>%{value:,}<br>%{percentRoot:.1%}',
                      hovertemplate='<b>%{label}</b><br>%{value:,} eventos<br>%{percentRoot:.1%} del total<extra></extra>',
                      marker=dict(line=dict(width=2, color='white')))
    fig.update_layout(**PLANTILLA, height=560,
                      title='Más de 9 de cada 10 eventos que no son sismos los provoca el ser humano<br>'
                            '<sup>Eventos registrados por el USGS que no son sismos, 1970-2019</sup>')
    return fig


def grafica_8():
    fig = px.bar(horas, x='Hora', y='Porcentaje', color='Tipo', barmode='group',
                 color_discrete_map={'Sismos': AZUL, 'Explosiones de cantera': NARANJA},
                 labels={'Hora': 'Hora solar local', 'Porcentaje': '% de los eventos de su tipo', 'Tipo': ''})
    fig.update_traces(hovertemplate='%{x}:00 h · %{y:.1f}%<extra></extra>')
    fig.add_vrect(x0=9.5, x1=17.5, fillcolor=NARANJA, opacity=0.07, line_width=0)
    fig.add_annotation(x=13.5, y=horas['Porcentaje'].max() * 1.05, text='Horario de trabajo', showarrow=False,
                       font=dict(color=NARANJA, size=13))
    fig.update_layout(**PLANTILLA, height=480, xaxis=dict(dtick=2), legend=dict(orientation='h', y=1.02, x=0),
                      title='Los sismos ocurren a cualquier hora; las explosiones, en horario laboral<br>'
                            '<sup>Distribución por hora del día en Estados Unidos, 1970-2019</sup>')
    return fig


def grafica_9():
    orden = profundidad.groupby('Región')['depth'].median().sort_values().index

    fig = px.box(profundidad, x='Región', y='depth', category_orders={'Región': list(orden)},
                 color_discrete_sequence=[NARANJA], points=False,
                 labels={'depth': 'Profundidad (km)', 'Región': ''})
    fig.update_traces(hovertemplate='%{x}<br>Profundidad: %{y:.1f} km<extra></extra>', marker=dict(opacity=0.4))
    fig.update_yaxes(autorange='reversed')
    fig.add_annotation(x='Alaska', y=150, text='Alaska: la placa del Pacífico<br>se hunde bajo Norteamérica',
                       showarrow=True, arrowhead=2, ax=-120, ay=30, font=dict(color=TEXTO))
    fig.update_layout(**PLANTILLA, height=520,
                      title='En Alaska los sismos ocurren mucho más profundo que en el resto de EE. UU.<br>'
                            '<sup>Profundidad de los sismos de magnitud 2.5 o más (muestra de hasta 3,000 por estado)</sup>')
    return fig


def grafica_10():
    colores = {'Estados Unidos': AZUL, 'Unión Soviética': ROJO, 'Francia': AMBAR, 'Otros países': GRIS}

    fig = px.scatter(nucleares, x='Fecha', y='mag', color='País', symbol='País', color_discrete_map=colores,
                     category_orders={'País': list(colores)}, marginal_x='rug',
                     hover_name='place', hover_data={'Fecha': '|%d/%m/%Y', 'País': False},
                     labels={'mag': 'Magnitud registrada', 'Fecha': 'Fecha'})
    fig.update_traces(marker=dict(size=8, opacity=0.8, line=dict(width=0.5, color='white')), selector=dict(mode='markers'))
    for fecha, texto, lado in [('1992-09-23', '1992: última prueba<br>de EE. UU.', 'right'),
                              ('1996-09-24', '1996: tratado que<br>prohíbe las pruebas', 'left')]:
        fig.add_shape(type='line', x0=fecha, x1=fecha, y0=0, y1=1, yref='y domain', xref='x',
                      line=dict(dash='dot', color=TEXTO, width=1))
        fig.add_annotation(x=fecha, y=7.3, text=texto, showarrow=False, xanchor=lado, xref='x', yref='y',
                           font=dict(color=TEXTO, size=12))
    fig.add_annotation(x='2017-09-03', y=6.3, text='Corea del Norte 2017 · M6.3', showarrow=True,
                       arrowhead=2, ax=-90, ay=-25, font=dict(color=TEXTO), xref='x', yref='y')
    fig.update_layout(**PLANTILLA, height=540, legend=dict(orientation='h', y=-0.15),
                      title='Las pruebas nucleares casi desaparecieron después de 1996<br>'
                            '<sup>Explosiones nucleares detectadas por los sismógrafos, 1970-2019</sup>')
    return fig


GRAFICAS = {
    1: grafica_1,
    2: grafica_2,
    3: grafica_3,
    4: grafica_4,
    5: grafica_5,
    6: grafica_6,
    7: grafica_7,
    8: grafica_8,
    9: grafica_9,
    10: grafica_10,
}

DESCRIPCIONES = {
    1: '''**Qué muestra:** cada punto es un sismo de magnitud 6 o más entre 1970 y 2019 (6,764 sismos). El tamaño es la magnitud y el color la profundidad.

**Conclusión:** los sismos fuertes no caen al azar: forman un anillo alrededor del océano Pacífico, el Cinturón de Fuego, donde chocan las placas tectónicas. Los más profundos (rojo oscuro) aparecen en Sudamérica, Fiji y Japón, donde una placa se hunde debajo de otra. Los dos más grandes del registro, Sumatra 2004 y Japón 2011, ambos de magnitud 9.1, están sobre ese anillo.

**Color:** escala **secuencial** del amarillo al rojo oscuro porque la profundidad es una variable continua y ordenada.''',
    2: '''**Qué muestra:** cuántos sismos hubo de cada magnitud, a partir de 4.5. El eje vertical está en escala logarítmica para que se vean también los sismos grandes, que son muy pocos.

**Conclusión:** en escala logarítmica las barras bajan casi en línea recta. Eso confirma la ley de Gutenberg-Richter: por cada punto que sube la magnitud hay unas 10 veces menos sismos. Hubo 68,544 sismos de magnitud 5, 6,081 de magnitud 6 y solo 645 de magnitud 7.

**Color:** un solo tono (**monocromático** naranja), porque es una sola variable y no hay grupos que distinguir.''',
    3: '''**Qué muestra:** las 15 regiones con más sismos de magnitud 5 o más entre 1970 y 2019.

**Conclusión:** Indonesia (8,465) y Japón (5,363) van muy por delante, seguidos de Papúa Nueva Guinea, Fiji y Filipinas. Casi todas las regiones del top son islas o costas del Pacífico, lo que confirma lo que se ve en el mapa. Alaska es la única región de Estados Unidos en la lista.

**Color:** **monocromático** naranja: entre más oscura la barra, más sismos. El color refuerza el orden del ranking sin agregar colores nuevos.''',
    4: '''**Qué muestra:** cuántos sismos de magnitud 6 o más hubo cada año. El color dice si el año quedó arriba (naranja) o abajo (azul) del promedio. 2019 no se incluye porque los datos solo llegan a marzo.

**Conclusión:** desde 1983 el número de sismos fuertes es bastante estable, alrededor de 137 por año, y no hay una tendencia de aumento. Los años más altos coinciden con megasismos y sus réplicas: 2011 (203 sismos, por Japón) es el máximo. Es decir, no "tiembla más que antes"; lo que cambia de un año a otro son los eventos grandes aislados. Los años 1973-1982 salen más bajos, probablemente por cambios en la forma de medir la magnitud en esa época, así que conviene no compararlos directamente.

**Color:** **divergente** azul-gris-naranja, porque la variable tiene un punto medio con significado (el promedio): el gris marca los años normales y los extremos se ven de inmediato.''',
    5: '''**Qué muestra:** los 683 sismos de magnitud 7 o más según su profundidad y magnitud. Las marcas en los bordes (*rugs*) muestran dónde se acumulan los datos en cada eje.

**Conclusión:** la gran mayoría de los sismos mayores son superficiales (menos de 70 km), y ahí están todos los de magnitud 8.5 o más, incluidos los dos de 9.1. También hay sismos profundos de hasta 700 km, pero rara vez pasan de magnitud 8. Los superficiales son además los más peligrosos, porque la energía llega a la superficie con menos pérdida.

**Color:** paleta **triádica** (naranja, verde y morado) porque son tres categorías sin relación entre sí. Como el naranja y el verde pueden confundirse con algunos tipos de daltonismo, cada grupo tiene también una forma de punto distinta.''',
    6: '''**Qué muestra:** cuántos sismos de magnitud 3 o más hubo cada año en Oklahoma y en California.

**Conclusión:** hasta 2008 Oklahoma tenía entre 0 y 3 sismos de este tamaño al año. A partir de 2009 empezaron a subir, y en 2015 llegaron a 841, más de cinco veces los de California, que es el estado sísmico por excelencia. El USGS relaciona este aumento con la inyección de aguas residuales de la extracción de petróleo y gas en el subsuelo. Desde 2016 bajaron, cuando se limitó esa inyección. Son sismos causados por la actividad humana. El pico de California en 1992 son las réplicas del sismo de Landers, de magnitud 7.3.

**Color:** **complementario** azul contra naranja porque son dos grupos que queremos contrastar: al estar en lados opuestos del círculo cromático, cada línea se distingue de inmediato.''',
    7: '''**Qué muestra:** los 81,697 eventos con magnitud registrada que no son sismos, agrupados según su origen (humano, natural u otro) y su tipo. El tamaño de cada rectángulo es el número de eventos. Los tipos muy pequeños se pueden ver pasando el mouse.

**Conclusión:** el 94.5 % de lo que registran los sismógrafos y no es un sismo lo provocamos nosotros: explosiones de canteras (54,481, dos de cada tres), explosiones sin especificar, voladuras mineras y hasta 733 pruebas nucleares. Lo natural es apenas el 4.9 % y viene casi todo de los sismos de hielo en Alaska. Por eso el USGS tiene que clasificar con cuidado cada evento: no todo lo que hace vibrar el suelo es un terremoto.

**Color:** esquema **análogo** (naranja, rojo y ámbar), colores vecinos en el círculo cromático, porque las tres categorías pertenecen a la misma familia (eventos que no son sismos). Como son tonos parecidos, cada rectángulo tiene su nombre y su número escritos.''',
    8: '''**Qué muestra:** a qué hora del día ocurren los sismos y las explosiones de cantera en Estados Unidos. Usamos la hora solar local (calculada con la longitud) para comparar estados con husos horarios distintos.

**Conclusión:** los 2.37 millones de sismos se reparten casi parejo en las 24 horas, alrededor de 4 % por hora, porque la naturaleza no tiene horario. Las 52,845 explosiones de cantera, en cambio, se concentran entre las 10 y las 17 horas, con el máximo a las 11, cuando trabajan las minas. Este patrón es una forma práctica de detectar explosiones que se registraron por error como sismos.

**Color:** **complementario** azul contra naranja, el mismo par de la gráfica de Oklahoma: azul para lo natural (sismos) y naranja para lo provocado por el hombre.''',
    9: '''**Qué muestra:** la profundidad de los sismos en siete regiones de Estados Unidos. El eje está invertido para que "más abajo" signifique "más profundo". Para que el dashboard no se trabe usamos una muestra aleatoria de hasta 3,000 sismos por estado.

**Conclusión:** en California, Nevada, Utah y Oklahoma casi todos los sismos ocurren a menos de 15 km. Alaska es la excepción: tiene muchos sismos de 50 a 200 km de profundidad, porque ahí la placa del Pacífico se hunde por debajo de la de Norteamérica (zona de subducción). Hawái también tiene algunos profundos, relacionados con sus volcanes.

**Color:** un solo tono (**monocromático** naranja) porque los estados ya están separados en el eje horizontal; darle un color a cada uno sería redundante.''',
    10: '''**Qué muestra:** las 733 explosiones nucleares que registraron los sismógrafos, según la fecha, la magnitud que provocaron y el país. Las marcas de arriba (*rug*) muestran cuándo hizo pruebas cada país.

**Conclusión:** durante la Guerra Fría había decenas de pruebas al año, sobre todo de Estados Unidos (353, en Nevada) y de la Unión Soviética (274, casi todas en Kazajistán). Estados Unidos hizo su última prueba en 1992 y en 1996 se firmó el tratado que las prohíbe, y desde entonces casi desaparecen. Las pocas que quedan son de India y Pakistán (1998) y de Corea del Norte (2006 a 2017); la de 2017 provocó un sismo de magnitud 6.3. Los sismógrafos sirven también para vigilar estas pruebas.

**Color:** **complementario dividido** (azul con rojo y ámbar, los vecinos de su opuesto) para los tres países con más pruebas, y gris para el resto. Cada país tiene además una forma de punto distinta.''',
}

OPCIONES = [
    {'label': '1. Mapa mundial de sismos fuertes', 'value': 1},
    {'label': '2. Distribución de magnitudes', 'value': 2},
    {'label': '3. Regiones con más sismos', 'value': 3},
    {'label': '4. Sismos fuertes por año', 'value': 4},
    {'label': '5. Profundidad vs. magnitud de los sismos mayores', 'value': 5},
    {'label': '6. Oklahoma vs. California', 'value': 6},
    {'label': '7. Eventos que no son sismos', 'value': 7},
    {'label': '8. Hora del día: sismos vs. explosiones', 'value': 8},
    {'label': '9. Profundidad por estado', 'value': 9},
    {'label': '10. Explosiones nucleares', 'value': 10},
]

# ----------------------------------------------------------------------------- app
app = Dash(__name__)
app.title = 'Sismos 1970-2019'

app.layout = html.Div(style={'maxWidth': '1150px', 'margin': '0 auto', 'padding': '24px',
                             'fontFamily': 'Arial, sans-serif', 'color': TEXTO}, children=[
    html.H1('Sismos en el mundo y en Norteamérica (1970-2019)', style={'color': NARANJA, 'marginBottom': '4px'}),
    dcc.Markdown('''
**Integrantes:** Juan Pablo Sepúlveda Rodríguez (A01706779) · Salvador Torres Uribe (A07045786)

Datos del Servicio Geológico de Estados Unidos (USGS) · [Dataset en Kaggle](https://www.kaggle.com/datasets/danielpe/earthquakes)
'''),
    html.Label('Elige una gráfica:', style={'fontWeight': 'bold', 'marginTop': '12px', 'display': 'block'}),
    dcc.Dropdown(id='selector', options=OPCIONES, value=1, clearable=False, style={'marginBottom': '16px'}),
    html.H2(id='titulo', style={'color': AZUL, 'fontSize': '22px'}),
    dcc.Loading(dcc.Graph(id='grafica', config={'displaylogo': False})),
    dcc.Markdown(id='descripcion', style={'fontSize': '16px', 'lineHeight': '1.6', 'background': '#F8F9FA',
                                           'padding': '16px 20px', 'borderLeft': f'4px solid {NARANJA}'}),
])


@app.callback(
    Output('titulo', 'children'),
    Output('grafica', 'figure'),
    Output('descripcion', 'children'),
    Input('selector', 'value'),
)
def actualizar(numero):
    nombre = next(o['label'] for o in OPCIONES if o['value'] == numero)
    return nombre, GRAFICAS[numero](), DESCRIPCIONES[numero]


if __name__ == '__main__':
    import webbrowser
    webbrowser.open('http://127.0.0.1:8050')
    app.run(debug=False)